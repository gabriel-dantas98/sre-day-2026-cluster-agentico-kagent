// gd · runbook — servidor local do notebook de shell.
// Só escuta em 127.0.0.1. Roda comandos de um runbook.yaml, streama stdout/stderr por SSE
// e grava cada execução em .runs/ para replay. Uma dependência: yaml.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import net from 'node:net';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import YAML from 'yaml';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const HOST = '127.0.0.1';
const PORT = Number(process.env.PORT || 4747);
const MODE = process.env.RUNBOOK_MODE === 'dry' ? 'dry' : 'live';
const REPO = path.resolve(process.env.REPO_DIR || path.join(ROOT, '..'));
const RUNBOOK_FILE = process.env.RUNBOOK_FILE || path.join(ROOT, 'runbook.yaml');
const RUNS_DIR = process.env.RUNS_DIR || path.join(ROOT, '.runs');
const PUBLIC = path.join(ROOT, 'public');
const MAX_EVENTS_BYTES = 2 * 1024 * 1024;
fs.mkdirSync(RUNS_DIR, { recursive: true });

// ---------- máscara de segredos ----------
const SECRET_KEY_RE = /(KEY|TOKEN|PASSWORD|PASSWD|SECRET|CREDENTIAL)/i;
function secretValues() {
  const out = new Set();
  for (const [k, v] of Object.entries(process.env)) {
    if (SECRET_KEY_RE.test(k) && v && v.length >= 6) out.add(v);
  }
  return [...out].sort((a, b) => b.length - a.length);
}
const PATTERNS = [
  [/sk-ant-[A-Za-z0-9_-]{16,}/g, 'sk-ant-***'],
  [/sk-(?:proj-)?[A-Za-z0-9_-]{20,}/g, 'sk-***'],
  [/\b(AKIA|ASIA)[0-9A-Z]{16}\b/g, '$1****************'],
  [/\bgh[pousr]_[A-Za-z0-9]{30,}\b/g, 'gh*_***'],
  [/\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b/g, 'jwt.***'],
  [/(aws_secret_access_key|aws_session_token|secretaccesskey|sessiontoken)(["'\s:=]+)([A-Za-z0-9/+=_-]{12,})/gi, '$1$2***'],
  [/^([A-Za-z0-9_.-]*(?:KEY|TOKEN|PASSWORD|PASSWD|SECRET)[A-Za-z0-9_.-]*)=(.+)$/gim, '$1=***'],
];
export function mask(text) {
  let t = text;
  for (const v of secretValues()) if (t.includes(v)) t = t.split(v).join('***');
  for (const [re, rep] of PATTERNS) t = t.replace(re, rep);
  return t;
}
const stripAnsi = (s) => s.replace(/\x1b\[[0-9;?]*[ -/]*[@-~]/g, '').replace(/\x1b\][^\x07]*\x07/g, '');

// ---------- runbook ----------
function expandVars(vars) {
  const out = {};
  for (const [k, v] of Object.entries(vars || {})) {
    out[k] = String(v).replace(/\$\{(\w+)\}/g, (_, n) => out[n] ?? process.env[n] ?? (n === 'REPO' ? REPO : ''));
  }
  return out;
}
function loadRunbook() {
  const doc = YAML.parse(fs.readFileSync(RUNBOOK_FILE, 'utf8'));
  const seen = new Set();
  const cells = [];
  for (const sec of doc.sections || []) {
    for (const c of sec.cells || []) {
      if (!c.id) throw new Error(`célula sem id na seção ${sec.id}`);
      if (seen.has(c.id)) throw new Error(`id duplicado: ${c.id}`);
      seen.add(c.id);
      c.type = c.type || (c.run ? 'shell' : 'markdown');
      c.section = sec.id;
      cells.push(c);
    }
  }
  return { doc, cells };
}
const publicCell = (c) => {
  const { dry, stdin, ...rest } = c;
  return { ...rest, hasStdin: !!stdin };
};

// ---------- execução ----------
const runs = new Map(); // id -> run vivo
const cellRunning = new Map(); // cellId -> runId

function runEnv(doc) {
  const vars = expandVars({ REPO, EKS_DIR: path.join(REPO, 'eks-demo'), ...(doc.vars || {}) });
  const env = { ...process.env };
  for (const [k, v] of Object.entries(vars)) if (env[k] === undefined) env[k] = v;
  env.REPO = REPO;
  env.PATH = `/opt/homebrew/bin:/usr/local/bin:${process.env.PATH || ''}`;
  env.NO_COLOR = '1';
  env.TERM = 'dumb';
  env.AWS_PAGER = '';
  env.RUNBOOK_MODE = MODE;
  return env;
}

function dryScript(cell) {
  if (cell.dry) return cell.dry;
  const lines = String(cell.run || '').split('\n').filter((l) => l.trim() && !l.trim().startsWith('#'));
  const echoes = lines.slice(0, 8).map((l) => `echo ${JSON.stringify('[dry] gd@platform:~$ ' + l)}; sleep 0.15`).join('\n');
  return `${echoes}\necho "[dry] modo simulado: nada foi executado."`;
}

function startRun(cell, doc, { batch, typed }) {
  const id = `${new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14)}-${cell.id}-${crypto.randomBytes(2).toString('hex')}`;
  const run = {
    id, cellId: cell.id, batch: batch || null, mode: MODE, startedAt: Date.now(), endedAt: null,
    exit: null, signal: null, durationMs: null, status: 'running', events: [], bytes: 0, subs: new Set(), truncated: false,
  };
  runs.set(id, run);
  cellRunning.set(cell.id, id);
  fs.mkdirSync(RUNS_DIR, { recursive: true });
  const file = path.join(RUNS_DIR, `${id}.jsonl`);
  const out = fs.createWriteStream(file);
  const meta = () => ({ id, cellId: cell.id, batch: run.batch, mode: MODE, startedAt: run.startedAt, endedAt: run.endedAt, exit: run.exit, signal: run.signal, durationMs: run.durationMs, status: run.status, truncated: run.truncated });
  out.write(JSON.stringify({ meta: meta() }) + '\n');

  const emit = (s, d) => {
    const ev = { i: run.events.length, t: Date.now() - run.startedAt, s, d };
    if (run.bytes > MAX_EVENTS_BYTES) { if (!run.truncated) { run.truncated = true; ev.s = 'sys'; ev.d = '… saída truncada (limite de 2 MB)'; } else return; }
    run.bytes += d.length;
    run.events.push(ev);
    out.write(JSON.stringify(ev) + '\n');
    for (const res of run.subs) res.write(`id: ${ev.i}\nevent: log\ndata: ${JSON.stringify(ev)}\n\n`);
  };

  const script = MODE === 'dry' ? dryScript(cell) : `${doc.prelude || ''}\n${cell.run}`;
  const cwd = path.resolve(REPO, cell.cwd || doc.cwd || '.');
  const child = spawn('/bin/bash', ['-c', script], { cwd: fs.existsSync(cwd) ? cwd : REPO, env: runEnv(doc), detached: true, stdio: ['pipe', 'pipe', 'pipe'] });
  run.child = child;
  emit('sys', `cwd ${path.relative(REPO, cwd) || '.'} · modo ${MODE}`);

  const buffers = { out: '', err: '' };
  const timers = {};
  const flush = (s, force) => {
    let b = buffers[s];
    const parts = b.split(/\r?\n|\r(?!\n)/);
    buffers[s] = force ? '' : parts.pop();
    if (force && parts[parts.length - 1] === '') parts.pop();
    for (const line of parts) emit(s, mask(stripAnsi(line)));
  };
  for (const [stream, key] of [[child.stdout, 'out'], [child.stderr, 'err']]) {
    stream.on('data', (chunk) => {
      buffers[key] += chunk.toString('utf8');
      flush(key, false);
      clearTimeout(timers[key]);
      if (buffers[key]) timers[key] = setTimeout(() => flush(key, true), 5000);
    });
  }
  const stdin = cell.stdin ? String(cell.stdin).replaceAll('{{typed}}', typed || '') : null;
  child.stdin.on('error', () => {});
  if (stdin && MODE === 'live') child.stdin.write(stdin.endsWith('\n') ? stdin : stdin + '\n');
  child.stdin.end();

  const killGroup = (sig) => { try { process.kill(-child.pid, sig); } catch { try { child.kill(sig); } catch {} } };
  const timeout = setTimeout(() => { emit('sys', `timeout de ${cell.timeout || 900}s, encerrando`); killGroup('SIGTERM'); }, (cell.timeout || 900) * 1000);
  run.cancel = () => { emit('sys', 'cancelado pelo usuário'); killGroup('SIGTERM'); setTimeout(() => killGroup('SIGKILL'), 3000); };

  let finished = false;
  const finish = (code, signal) => {
    if (finished) return; finished = true;
    clearTimeout(timeout);
    flush('out', true); flush('err', true);
    run.exit = code; run.signal = signal; run.endedAt = Date.now(); run.durationMs = run.endedAt - run.startedAt;
    run.status = signal ? 'cancelled' : code === 0 ? 'ok' : 'fail';
    emit('sys', `exit ${code ?? signal} · ${(run.durationMs / 1000).toFixed(1)}s`);
    for (const res of run.subs) { res.write(`event: end\ndata: ${JSON.stringify(meta())}\n\n`); res.end(); }
    run.subs.clear();
    out.end(JSON.stringify({ meta: meta() }) + '\n');
    fs.writeFileSync(path.join(RUNS_DIR, `${id}.meta.json`), JSON.stringify(meta()));
    cellRunning.delete(cell.id);
    setTimeout(() => runs.delete(id), 60_000);
  };
  child.on('close', finish);
  child.on('error', (e) => { emit('err', `falha ao iniciar: ${e.message}`); finish(127, null); });
  run.meta = meta;
  return run;
}

function listMetas() {
  const metas = [];
  for (const f of fs.readdirSync(RUNS_DIR)) {
    if (!f.endsWith('.meta.json')) continue;
    try { metas.push(JSON.parse(fs.readFileSync(path.join(RUNS_DIR, f), 'utf8'))); } catch {}
  }
  for (const r of runs.values()) if (r.status === 'running') metas.push(r.meta());
  return metas.sort((a, b) => b.startedAt - a.startedAt);
}
function readRun(id) {
  if (!/^[\w.-]+$/.test(id)) return null;
  const live = runs.get(id);
  if (live) return { meta: live.meta(), events: live.events };
  const f = path.join(RUNS_DIR, `${id}.jsonl`);
  if (!fs.existsSync(f)) return null;
  const lines = fs.readFileSync(f, 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l));
  const metas = lines.filter((l) => l.meta);
  return { meta: metas[metas.length - 1].meta, events: lines.filter((l) => !l.meta) };
}

// ---------- A2A (chat) ----------
let pf = null; // port-forward gerenciado para o controller do kagent
async function portOpen(port) {
  return new Promise((resolve) => {
    const s = net.connect(port, '127.0.0.1');
    s.once('connect', () => { s.destroy(); resolve(true); });
    s.once('error', () => resolve(false));
  });
}
async function a2aBase(doc) {
  if (process.env.A2A_URL) return process.env.A2A_URL.replace(/\/$/, '');
  if (MODE === 'dry') return `http://${HOST}:${PORT}/mock`;
  const c = doc.chat || {};
  const port = c.local_port || 18083;
  if (!(await portOpen(port))) {
    if (pf) { try { process.kill(-pf.pid, 'SIGTERM'); } catch {} }
    const env = runEnv(doc);
    pf = spawn('kubectl', ['--context', env.CTX || 'sre-day', '-n', c.namespace || 'kagent', 'port-forward', `svc/${c.service || 'kagent-controller'}`, `${port}:${c.service_port || 8083}`], { env, detached: true, stdio: 'ignore' });
    pf.unref();
    for (let i = 0; i < 40 && !(await portOpen(port)); i++) await new Promise((r) => setTimeout(r, 250));
    if (!(await portOpen(port))) throw new Error('port-forward do kagent-controller não abriu (cluster no ar? contexto sre-day?)');
  }
  return `http://127.0.0.1:${port}`;
}
export function a2aBody(doc, text, contextId, method) {
  const c = doc.chat || {};
  const legacy = method === 'message/send'; // A2A 0.3 (kagent 0.x); kagent 1.0 fala SendMessage
  const msg = legacy
    ? { kind: 'message', messageId: crypto.randomUUID(), role: 'user', parts: [{ kind: 'text', text }] }
    : { messageId: crypto.randomUUID(), role: 'ROLE_USER', parts: [{ text }] };
  if (contextId) msg.contextId = contextId;
  return { jsonrpc: '2.0', id: crypto.randomUUID(), method, params: { message: msg } };
}
// A2A 1.0 devolve result.task.{status.message, artifacts[].parts[], history[]}; 0.3 devolve result.{status,artifacts}.
// Parts: {text} (1.0) ou {kind:'text',text} (0.3); chamadas de tool vêm como {data:{name,args}} com metadata part-type.
function collectParts(json) {
  const r = json?.result || {};
  const task = r.task || r;
  const out = { texts: [], tools: [] };
  const seen = new Set();
  const addText = (t) => { const k = t.trim(); if (k && !seen.has(k)) { seen.add(k); out.texts.push(t); } };
  const walkParts = (parts = []) => {
    for (const p of parts) {
      const type = p?.metadata?.['kagent.dev/a2a/part-type'];
      if (typeof p?.text === 'string' && !type) addText(p.text);
      else if (type === 'function_call' && p.data?.name) out.tools.push({ name: p.data.name, args: p.data.args || {} });
    }
  };
  for (const art of task.artifacts || []) walkParts(art.parts);
  walkParts(task.status?.message?.parts);
  walkParts((r.message || {}).parts);
  return out;
}
async function chat(doc, { agent, text, contextId }) {
  const c = doc.chat || {};
  const base = await a2aBase(doc);
  const urlPath = (c.path || '/agents/kagent/{agent}').replace('{agent}', encodeURIComponent(agent));
  const headers = { 'Content-Type': 'application/json', ...(c.headers || {}) };
  const t0 = Date.now();
  const ctl = new AbortController();
  const to = setTimeout(() => ctl.abort(), (c.timeout || 180) * 1000);
  try {
    let last = null;
    for (const method of c.methods || ['SendMessage', 'message/send']) {
      const body = a2aBody(doc, text, contextId, method);
      const res = await fetch(base + urlPath, { method: 'POST', headers, body: JSON.stringify(body), signal: ctl.signal });
      const raw = await res.text();
      let json = null; try { json = JSON.parse(raw); } catch {}
      const err = json?.error?.message;
      last = { res, raw, json, body, err, method };
      if (json?.error?.code === -32601) continue; // método não existe nessa versão do A2A: tenta o próximo
      break;
    }
    const { res, raw, json, body, err, method } = last;
    const { texts, tools } = json ? collectParts(json) : { texts: [], tools: [] };
    const state = json?.result?.status?.state || json?.result?.task?.status?.state || null;
    const ctxId = json?.result?.contextId || json?.result?.task?.contextId || contextId || null;
    const hint = res.status === 409 ? 'o agente existe mas ainda não está Ready (kubectl -n kagent get agents)' : res.status === 404 ? 'agente não encontrado' : '';
    return {
      ok: res.ok && !err, httpStatus: res.status, method, state, tools, contextId: ctxId, durationMs: Date.now() - t0,
      text: mask(texts.join('\n\n') || err || hint || (json ? '(resposta sem texto, veja o JSON bruto)' : raw.slice(0, 600))),
      request: { url: base.replace(/^http:\/\/127\.0\.0\.1:\d+/, 'http://127.0.0.1:<pf>') + urlPath, headers, body },
      raw: mask(json ? JSON.stringify(json, null, 2) : raw.slice(0, 4000)),
    };
  } finally { clearTimeout(to); }
}

// ---------- HTTP ----------
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.png': 'image/png', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.json': 'application/json', '.ico': 'image/x-icon' };
const send = (res, code, obj) => { res.writeHead(code, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }); res.end(JSON.stringify(obj)); };
const readBody = (req) => new Promise((resolve, reject) => { let b = ''; req.on('data', (c) => { b += c; if (b.length > 1e6) req.destroy(); }); req.on('end', () => { try { resolve(b ? JSON.parse(b) : {}); } catch (e) { reject(e); } }); });
const hostOk = (req) => /^(127\.0\.0\.1|localhost)(:\d+)?$/.test(req.headers.host || '');

const server = http.createServer(async (req, res) => {
  try {
    if (!hostOk(req)) return send(res, 403, { error: 'host não permitido' });
    const url = new URL(req.url, `http://${HOST}:${PORT}`);
    const p = url.pathname;

    // mock A2A só no modo dry
    if (p.startsWith('/mock/') && MODE === 'dry') {
      const body = await readBody(req).catch(() => ({}));
      const agent = p.split('/').pop();
      const q = body?.params?.message?.parts?.[0]?.text || '';
      return send(res, 200, { jsonrpc: '2.0', id: body.id, result: { kind: 'task', contextId: 'dry-ctx', status: { state: 'completed', message: { role: 'agent', parts: [{ kind: 'text', text: `[mock ${agent}] recebi: "${q}". no cluster de verdade eu consultaria kubectl/PromQL. aqui é só o modo dry.` }] } } } });
    }

    if (p.startsWith('/api/')) {
      if (req.method === 'POST') {
        const origin = req.headers.origin;
        if ((origin && !/^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?$/.test(origin)) || req.headers['x-runbook'] !== '1') return send(res, 403, { error: 'origem não permitida' });
      }
      if (p === '/api/runbook') {
        const { doc, cells } = loadRunbook();
        return send(res, 200, {
          mode: MODE, repo: REPO, title: doc.title, subtitle: doc.subtitle, prelude: doc.prelude || '', vars: doc.vars || {},
          agents: doc.agents || [], chat: { agents: (doc.chat || {}).agents || [], path: (doc.chat || {}).path },
          sections: (doc.sections || []).map((s) => ({ id: s.id, title: s.title, eyebrow: s.eyebrow, lede: s.lede, icon: s.icon, cells: s.cells.map((c) => publicCell(cells.find((x) => x.id === c.id))) })),
        });
      }
      if (p === '/api/runs' && req.method === 'GET') {
        let metas = listMetas();
        if (url.searchParams.get('cell')) metas = metas.filter((m) => m.cellId === url.searchParams.get('cell'));
        if (url.searchParams.get('batch')) metas = metas.filter((m) => m.batch === url.searchParams.get('batch'));
        return send(res, 200, { runs: metas.slice(0, Number(url.searchParams.get('limit') || 500)) });
      }
      if (p === '/api/batches') {
        const by = new Map();
        for (const m of listMetas()) if (m.batch) { const b = by.get(m.batch) || { batch: m.batch, startedAt: m.startedAt, cells: 0, fail: 0 }; b.cells++; if (m.status === 'fail') b.fail++; b.startedAt = Math.min(b.startedAt, m.startedAt); by.set(m.batch, b); }
        return send(res, 200, { batches: [...by.values()].sort((a, b) => b.startedAt - a.startedAt) });
      }
      let m;
      if ((m = p.match(/^\/api\/runs\/([\w.-]+)\/stream$/))) {
        const run = runs.get(m[1]);
        res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-store', Connection: 'keep-alive' });
        const past = run ? run.events : (readRun(m[1])?.events || []);
        const from = Number(req.headers['last-event-id'] ?? url.searchParams.get('from') ?? 0) || 0;
        for (const ev of past.slice(from)) res.write(`id: ${ev.i}\nevent: log\ndata: ${JSON.stringify(ev)}\n\n`);
        if (run && run.status === 'running') { run.subs.add(res); req.on('close', () => run.subs.delete(res)); }
        else { const r = readRun(m[1]); res.write(`event: end\ndata: ${JSON.stringify(r?.meta || {})}\n\n`); res.end(); }
        return;
      }
      if ((m = p.match(/^\/api\/runs\/([\w.-]+)$/)) && req.method === 'GET') {
        const r = readRun(m[1]);
        return r ? send(res, 200, r) : send(res, 404, { error: 'run não encontrado' });
      }
      if ((m = p.match(/^\/api\/runs\/([\w.-]+)\/cancel$/)) && req.method === 'POST') {
        const r = runs.get(m[1]);
        if (!r || r.status !== 'running') return send(res, 404, { error: 'não está rodando' });
        r.cancel(); return send(res, 200, { ok: true });
      }
      if ((m = p.match(/^\/api\/cells\/([\w.-]+)\/run$/)) && req.method === 'POST') {
        const { doc, cells } = loadRunbook();
        const cell = cells.find((c) => c.id === m[1]);
        if (!cell || cell.type !== 'shell') return send(res, 404, { error: 'célula shell não encontrada' });
        const body = await readBody(req);
        if (cell.danger && body.confirm !== true) return send(res, 403, { error: `célula perigosa (${cell.danger}): precisa de confirmação` });
        if (cell.danger === 'destroy' && body.typed !== 'destroy') return send(res, 403, { error: "digite 'destroy' para confirmar" });
        if (cellRunning.has(cell.id)) return send(res, 409, { error: 'já está rodando', runId: cellRunning.get(cell.id) });
        const run = startRun(cell, doc, { batch: body.batch, typed: body.typed });
        return send(res, 200, { runId: run.id, meta: run.meta() });
      }
      if (p === '/api/chat' && req.method === 'POST') {
        const { doc } = loadRunbook();
        const body = await readBody(req);
        if (!body.agent || !body.text) return send(res, 400, { error: 'agent e text são obrigatórios' });
        try { return send(res, 200, await chat(doc, body)); }
        catch (e) { return send(res, 502, { ok: false, text: `falha no A2A: ${mask(String(e.message || e))}`, durationMs: 0 }); }
      }
      return send(res, 404, { error: 'rota não existe' });
    }

    // estáticos
    let file = p === '/' ? '/index.html' : decodeURIComponent(p);
    const full = path.normalize(path.join(PUBLIC, file));
    if (!full.startsWith(PUBLIC) || !fs.existsSync(full) || fs.statSync(full).isDirectory()) { res.writeHead(404); return res.end('404'); }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(full)] || 'application/octet-stream', 'Cache-Control': 'no-cache' });
    fs.createReadStream(full).pipe(res);
  } catch (e) {
    send(res, 500, { error: mask(String(e.message || e)) });
  }
});

server.listen(PORT, HOST, () => {
  console.log(`— gd · runbook em http://${HOST}:${PORT}  (modo ${MODE}, repo ${REPO})`);
});
const bye = () => { if (pf) { try { process.kill(-pf.pid, 'SIGTERM'); } catch {} } process.exit(0); };
process.on('SIGINT', bye); process.on('SIGTERM', bye);
