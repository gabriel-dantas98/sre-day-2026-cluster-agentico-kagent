// argo-ui: painel mínimo "Argo Events + kagent" para a demo do SRE Day.
// Fluxo: botão -> cria ConfigMap (label alerta=sre-day) em demo-events
//        -> EventSource configmap-alerta -> Sensor vigia-ui -> POST /events aqui
//        -> este pod chama o primeiro-agente via A2A 1.0 (SendMessage) -> mostra a resposta.
// Sem dependências: node:22-alpine + este arquivo (montado via ConfigMap).
import http from 'node:http';
import https from 'node:https';
import fs from 'node:fs';
import crypto from 'node:crypto';

const PORT = Number(process.env.PORT || 8080);
const AGENT = process.env.AGENT || 'primeiro-agente';
const A2A = (process.env.A2A_URL || 'http://kagent-controller.kagent.svc.cluster.local:8083') + `/agents/kagent/${AGENT}`;
const EV_NS = process.env.EVENTS_NAMESPACE || 'demo-events';
const SA = '/var/run/secrets/kubernetes.io/serviceaccount';
const events = [];

function k8s(method, path, body) {
  const token = fs.readFileSync(`${SA}/token`, 'utf8');
  const ca = fs.readFileSync(`${SA}/ca.crt`);
  return new Promise((resolve, reject) => {
    const req = https.request({ host: 'kubernetes.default.svc', port: 443, path, method, ca,
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' } }, (res) => {
      let b = ''; res.on('data', (c) => (b += c)); res.on('end', () => { try { resolve(JSON.parse(b)); } catch { resolve({ raw: b }); } });
    });
    req.on('error', reject);
    if (body) req.write(JSON.stringify(body));
    req.end();
  });
}

function collect(json) {
  const task = json?.result?.task || json?.result || {};
  const tools = [];
  const textsOf = (parts = []) => parts.filter((p) => {
    const t = p?.metadata?.['kagent.dev/a2a/part-type'];
    if (t === 'function_call' && p.data?.name) tools.push(p.data.name);
    return typeof p?.text === 'string' && !t && p.text.trim();
  }).map((p) => p.text);
  const hist = (task.history || []).filter((h) => h.role !== 'ROLE_USER' && h.role !== 'user').flatMap((h) => textsOf(h.parts));
  const arts = (task.artifacts || []).flatMap((a) => textsOf(a.parts));
  const stat = textsOf(task.status?.message?.parts);
  const text = arts.at(-1) || stat.at(-1) || hist.at(-1) || json?.error?.message || '(sem texto)';
  return { text, tools: [...new Set(tools)], state: task.status?.state };
}

async function askAgent(ev) {
  const text = `Alerta vindo do Argo Events: o ConfigMap ${ev.name} foi criado em ${ev.namespace} (nota: ${ev.nota || '-'}). ` +
    `Verifique o deployment web no namespace demo-agente (réplicas e pods) sem alterar nada e responda em até 3 linhas.`;
  const body = { jsonrpc: '2.0', id: crypto.randomUUID(), method: 'SendMessage',
    params: { message: { messageId: crypto.randomUUID(), role: 'ROLE_USER', parts: [{ text }] } } };
  const t0 = Date.now();
  try {
    const r = await fetch(A2A, { method: 'POST', headers: { 'Content-Type': 'application/json', 'A2A-Version': '1.0' }, body: JSON.stringify(body), signal: AbortSignal.timeout(180000) });
    const out = collect(await r.json());
    Object.assign(ev, { status: 'respondido', answer: out.text, tools: out.tools, ms: Date.now() - t0 });
  } catch (e) { Object.assign(ev, { status: 'erro', answer: String(e.message || e), ms: Date.now() - t0 }); }
}

const send = (res, code, obj, type = 'application/json') => { res.writeHead(code, { 'Content-Type': type, 'Cache-Control': 'no-store' }); res.end(type === 'application/json' ? JSON.stringify(obj) : obj); };
const readBody = (req) => new Promise((r) => { let b = ''; req.on('data', (c) => (b += c)); req.on('end', () => { try { r(JSON.parse(b || '{}')); } catch { r({}); } }); });

http.createServer(async (req, res) => {
  const p = new URL(req.url, 'http://x').pathname;
  if (p === '/healthz') return send(res, 200, { ok: true });
  if (p === '/events' && req.method === 'POST') {           // chamado pelo Sensor vigia-ui
    const b = await readBody(req);
    const ev = { id: b.uid || crypto.randomUUID(), at: new Date().toISOString(), name: b.name, namespace: b.namespace, nota: b.nota, source: 'Sensor vigia-ui', status: 'agente pensando…' };
    if (!events.find((e) => e.id === ev.id)) { events.unshift(ev); askAgent(ev); }
    return send(res, 202, { accepted: true });
  }
  if (p === '/api/trigger' && req.method === 'POST') {       // botão da UI
    const name = `alerta-${new Date().toISOString().slice(11, 19).replace(/:/g, '')}`;
    const r = await k8s('POST', `/api/v1/namespaces/${EV_NS}/configmaps`, { apiVersion: 'v1', kind: 'ConfigMap',
      metadata: { name, labels: { alerta: 'sre-day', origem: 'argo-ui' } }, data: { nota: 'nginx lento segundo o usuário' } });
    return send(res, 200, { created: r?.metadata?.name || null, error: r?.message });
  }
  if (p === '/api/state') {
    const [es, se] = await Promise.all([
      k8s('GET', '/apis/argoproj.io/v1alpha1/namespaces/argo-events/eventsources'),
      k8s('GET', '/apis/argoproj.io/v1alpha1/namespaces/argo-events/sensors')]).catch(() => [{}, {}]);
    const cond = (o) => (o.status?.conditions || []).every((c) => c.status === 'True') ? 'Ready' : 'NotReady';
    return send(res, 200, { agent: AGENT, events: events.slice(0, 8),
      eventSources: (es.items || []).map((o) => ({ name: o.metadata.name, status: cond(o) })),
      sensors: (se.items || []).map((o) => ({ name: o.metadata.name, status: cond(o) })) });
  }
  return send(res, 200, fs.readFileSync(new URL('./index.html', import.meta.url), 'utf8'), 'text/html; charset=utf-8');
}).listen(PORT, () => console.log(`argo-ui em :${PORT}, agente ${AGENT}`));
