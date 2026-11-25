// gd · runbook — frontend sem build. Vanilla ES module.
const $ = (s, r = document) => r.querySelector(s);
const el = (tag, attrs = {}, ...kids) => {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k === 'class') n.className = v; else if (k === 'html') n.innerHTML = v;
    else if (k.startsWith('on')) n.addEventListener(k.slice(2), v); else if (v !== false && v != null) n.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) if (k != null) n.append(k.nodeType ? k : document.createTextNode(k));
  return n;
};
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const api = async (path, opts = {}) => {
  const res = await fetch(path, { ...opts, headers: { 'Content-Type': 'application/json', 'X-Runbook': '1', ...(opts.headers || {}) } });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw Object.assign(new Error(body.error || res.statusText), { status: res.status, body });
  return body;
};
const fmtDur = (ms) => (ms == null ? '' : ms < 1000 ? `${ms}ms` : ms < 60000 ? `${(ms / 1000).toFixed(1)}s` : `${Math.floor(ms / 60000)}m${String(Math.round((ms % 60000) / 1000)).padStart(2, '0')}s`);
const fmtTime = (t) => new Date(t).toLocaleString('pt-BR', { timeZone: 'America/Sao_Paulo', day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' });
const icon = (name, size) => (window.GDPixelIcons?.ICONS[name] ? 'data:image/svg+xml;utf8,' + encodeURIComponent(GDPixelIcons.toSVG(name, { size })) : '');
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

const S = { rb: null, cells: new Map(), order: [], view: '', batchLive: null, abortRunAll: false, collapsedAll: false };

// ---------- markdown mínimo ----------
function md(text) {
  const inline = (s) => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>').replace(/\[([^\]]+)\]\((https?:[^)]+)\)/g, '<a href="$2" target="_blank" rel="noreferrer">$1</a>');
  const out = []; let list = null;
  for (const raw of text.trim().split('\n')) {
    const l = raw.trimEnd();
    if (/^\s*[-*] /.test(l)) { (list ||= []).push(`<li>${inline(l.replace(/^\s*[-*] /, ''))}</li>`); continue; }
    if (list) { out.push(`<ul>${list.join('')}</ul>`); list = null; }
    if (!l) continue;
    const h = l.match(/^#{1,3} (.*)/);
    out.push(h ? `<h3>${inline(h[1])}</h3>` : `<p>${inline(l)}</p>`);
  }
  if (list) out.push(`<ul>${list.join('')}</ul>`);
  return out.join('');
}

// ---------- realce simples do shell ----------
function hl(code) {
  return code.split('\n').map((line) => {
    if (/^\s*#/.test(line)) return `<span class="cm">${esc(line)}</span>`;
    return esc(line)
      .replace(/(&quot;[^&]*?&quot;|'[^']*?')/g, '<span class="st">$1</span>')
      .replace(/(\$\{?[A-Za-z_][A-Za-z0-9_]*\}?)/g, '<span class="vr">$1</span>')
      .replace(/\b(if|then|else|fi|for|do|done|exit|echo|cd|sleep|export)\b/g, '<span class="kw">$1</span>');
  }).join('\n');
}

// ---------- estado por célula ----------
function cellState(id) {
  if (!S.cells.has(id)) S.cells.set(id, { id, status: 'idle', meta: null, lines: [], runId: null, history: [], es: null, replayTimer: null });
  return S.cells.get(id);
}
const statusLabel = { idle: 'idle', running: 'rodando', ok: 'ok', fail: 'falhou', cancelled: 'cancelado' };

function lineClass(s, d) {
  if (s === 'sys') return 'l-sys';
  if (/^(PASS|OK)\b/.test(d)) return 'l-out t-pass';
  if (/^FAIL\b/.test(d)) return 'l-out t-fail';
  if (/^(WARN|SKIP)\b/.test(d)) return 'l-out t-warn';
  return 'l-' + s;
}

// ---------- render do output ----------
function ensureOut(card, st) {
  let out = $('.out', card);
  if (!out) return null;
  return out;
}
function paintOut(id) {
  const st = cellState(id), card = $(`[data-cell="${id}"]`);
  if (!card) return;
  card.className = card.className.replace(/\bs-\w+\b/g, '').replace(/\brunning\b/g, '').trim() + ` s-${st.status}` + (st.status === 'running' ? ' running' : '');
  const chip = $('.st-chip', card);
  if (chip) { chip.className = `chip st-chip ${st.status}`; chip.textContent = statusLabel[st.status]; }
  const meta = $('.cell-meta', card);
  if (meta) {
    const m = st.meta;
    meta.textContent = m && m.status !== 'running' && m.durationMs != null ? `exit ${m.exit ?? m.signal} · ${fmtDur(m.durationMs)} · ${fmtTime(m.startedAt)}${m.mode === 'dry' ? ' · dry' : ''}` : '';
  }
  const run = $('.run', card), stop = $('.stop', card);
  if (run) { run.disabled = st.status === 'running'; }
  if (stop) stop.hidden = st.status !== 'running';
  paintPods();
}
function appendLines(id, evs) {
  const st = cellState(id), card = $(`[data-cell="${id}"]`);
  const body = $('.out-body .lines', card);
  if (!body) return;
  const wrap = $('.out-body', card);
  const stick = wrap.scrollTop + wrap.clientHeight >= wrap.scrollHeight - 24;
  const frag = document.createDocumentFragment();
  for (const ev of evs) {
    if (st.lines.length >= 6000) { if (st.lines.length === 6000) frag.append(el('div', { class: 'ln l-sys' }, '… exibição truncada em 6000 linhas (o arquivo em .runs/ tem tudo)')); st.lines.push(null); continue; }
    st.lines.push(ev);
    frag.append(el('div', { class: `ln ${lineClass(ev.s, ev.d)}` }, ev.d || ' '));
  }
  body.append(frag);
  if (stick) wrap.scrollTop = wrap.scrollHeight;
}
function resetOut(id, meta, title) {
  const st = cellState(id), card = $(`[data-cell="${id}"]`);
  st.lines = [];
  const out = $('.out', card);
  out.hidden = false;
  $('.out-body', card).innerHTML = '';
  const cell = S.cellDefs.get(id);
  $('.out-body', card).append(el('div', { class: 'out-prompt', html: `<span class="u">gd@platform</span>:<span class="p">~</span>$ ${esc(cell.title)}` }), el('div', { class: 'lines' }));
  const hd = $('.out-head .what', card);
  hd.textContent = meta ? `saída · ${fmtTime(meta.startedAt)}${meta.batch ? ' · sessão ' + meta.batch.slice(-6) : ''}` : 'saída';
}
function setCollapsed(id, v) {
  const card = $(`[data-cell="${id}"]`); if (!card) return;
  $('.out', card).classList.toggle('collapsed', v);
  $('.out-head .twisty', card).textContent = v ? '▸' : '▾';
}
function finishFoot(id, meta) {
  const card = $(`[data-cell="${id}"]`), wrap = $('.out-body', card);
  wrap.querySelector('.out-foot')?.remove();
  const ok = meta.status === 'ok';
  wrap.append(el('div', { class: 'out-foot', html: `<span class="${ok ? 'ok' : 'fail'}">${ok ? '✓' : '✗'} exit ${meta.exit ?? meta.signal}</span> · ${fmtDur(meta.durationMs)}${meta.truncated ? ' · truncado' : ''}` }));
}

// ---------- executar ----------
function stream(id, runId, from = 0) {
  const st = cellState(id);
  st.es?.close();
  return new Promise((resolve) => {
    const es = new EventSource(`/api/runs/${runId}/stream?from=${from}`);
    st.es = es;
    let pending = [], raf = 0;
    const flush = () => { raf = 0; const p = pending; pending = []; appendLines(id, p); };
    es.addEventListener('log', (e) => { pending.push(JSON.parse(e.data)); if (!raf) raf = requestAnimationFrame(flush); });
    es.addEventListener('end', (e) => {
      es.close(); flush();
      const meta = JSON.parse(e.data);
      st.status = meta.status; st.meta = meta; st.runId = runId;
      finishFoot(id, meta); paintOut(id); loadHistory(id);
      resolve(meta);
    });
    es.onerror = () => { if (es.readyState === EventSource.CLOSED) resolve(st.meta); };
  });
}
async function runCell(id, { confirm = false, typed, batch } = {}) {
  const st = cellState(id);
  if (st.status === 'running') return st.meta;
  stopReplay(id);
  const body = { confirm, typed, batch: batch || S.batchLive };
  const r = await api(`/api/cells/${id}/run`, { method: 'POST', body: JSON.stringify(body) });
  st.status = 'running'; st.meta = r.meta; st.runId = r.runId;
  $(`[data-cell="${id}"]`).classList.remove('replaying');
  resetOut(id, r.meta); setCollapsed(id, false); paintOut(id);
  return stream(id, r.runId);
}
function askConfirm(id) {
  const card = $(`[data-cell="${id}"]`), def = S.cellDefs.get(id);
  return new Promise((resolve) => {
    $('.confirm', card)?._done?.(false);
    const destroy = def.danger === 'destroy';
    const input = destroy ? el('input', { type: 'text', placeholder: "digite destroy", autocomplete: 'off', 'aria-label': 'digite destroy para confirmar' }) : null;
    const go = el('button', { class: `op-btn btn-sm ${destroy ? 'op-btn--pager' : 'op-btn--primary'}`, disabled: destroy }, destroy ? 'apagar tudo' : 'confirmar e rodar');
    const no = el('button', { class: 'op-btn op-btn--ghost btn-sm' }, 'cancelar');
    const bar = el('div', { class: `confirm ${destroy ? 'destroy' : ''}`, role: 'alertdialog' },
      el('span', { class: 'msg' }, destroy ? 'isso APAGA o cluster e para a cobrança. não volta. digite destroy pra liberar.' : 'isso escreve na AWS / no cluster. confirma?'), input, go, no);
    const done = (v, typed) => { bar.remove(); resolve(v ? { confirm: true, typed } : null); };
    bar._done = done;
    input?.addEventListener('input', () => { go.disabled = input.value.trim() !== 'destroy'; });
    input?.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !go.disabled) go.click(); });
    go.addEventListener('click', () => done(true, input?.value.trim()));
    no.addEventListener('click', () => done(false));
    $('.cell-code', card).after(bar);
    (input || go).focus();
  });
}
async function clickRun(id) {
  const def = S.cellDefs.get(id);
  let opts = {};
  if (def.danger) { opts = await askConfirm(id); if (!opts) return; }
  try { await runCell(id, opts); } catch (e) { toast(id, e.message); }
}
function toast(id, msg) {
  const card = $(`[data-cell="${id}"]`);
  resetOut(id, null); const st = cellState(id); st.status = 'fail'; paintOut(id);
  appendLines(id, [{ s: 'err', d: msg }]);
}
async function stopCell(id) { const st = cellState(id); if (st.runId) await api(`/api/runs/${st.runId}/cancel`, { method: 'POST', body: '{}' }).catch(() => {}); }

// ---------- run all ----------
async function runFrom(startIdx) {
  if (S.runAllActive) return;
  S.runAllActive = true; S.abortRunAll = false;
  S.batchLive = 'b' + new Date().toISOString().replace(/[-:T.Z]/g, '').slice(0, 14);
  const list = S.order.filter((c) => c.type === 'shell').slice();
  const startPos = list.findIndex((c) => S.order.indexOf(c) >= startIdx);
  const todo = startPos < 0 ? [] : list.slice(startPos);
  const runner = $('#runner'); runner.hidden = false;
  let i = 0, failed = false;
  for (const c of todo) {
    i++;
    if (S.abortRunAll) break;
    $('#runner-text').textContent = `${i}/${todo.length} · ${c.title}`;
    $(`[data-cell="${c.id}"]`).scrollIntoView({ block: 'center', behavior: reduced ? 'auto' : 'smooth' });
    let opts = {};
    if (c.danger) {
      $('#runner-text').textContent = `${i}/${todo.length} · aguardando confirmação · ${c.title}`;
      opts = await askConfirm(c.id);
      if (!opts) continue; // pulou
    }
    let meta;
    try { meta = await runCell(c.id, opts); } catch (e) { toast(c.id, e.message); meta = { status: 'fail' }; }
    if (meta?.status !== 'ok' && !$('#runner-cont').checked) { failed = true; break; }
  }
  $('#runner-text').textContent = S.abortRunAll ? 'interrompido' : failed ? 'parou na primeira falha' : 'fim da sequência';
  setTimeout(() => { $('#runner').hidden = true; }, 2500);
  S.runAllActive = false; S.batchLive = null;
  loadSessions();
}

// ---------- histórico / replay ----------
async function loadHistory(id) {
  const r = await api(`/api/runs?cell=${id}&limit=25`).catch(() => null);
  const st = cellState(id); if (!r) return;
  st.history = r.runs;
  const sel = $(`[data-cell="${id}"] .hist`);
  if (!sel) return;
  sel.innerHTML = '';
  sel.append(el('option', { value: '' }, `histórico (${r.runs.length})`));
  for (const m of r.runs) sel.append(el('option', { value: m.id }, `${m.status === 'ok' ? '✓' : m.status === 'running' ? '…' : '✗'} ${fmtTime(m.startedAt)} · ${fmtDur(m.durationMs)}${m.mode === 'dry' ? ' · dry' : ''}`));
  sel.hidden = r.runs.length === 0;
}
async function showRun(id, runId, { replay = false, speed = 0 } = {}) {
  const st = cellState(id);
  stopReplay(id);
  const r = await api(`/api/runs/${runId}`);
  st.meta = r.meta; st.runId = runId; st.status = r.meta.status;
  resetOut(id, r.meta); setCollapsed(id, false); paintOut(id);
  const card = $(`[data-cell="${id}"]`);
  card.classList.toggle('replaying', replay);
  if (r.meta.status === 'running') return stream(id, runId);
  if (!replay) { appendLines(id, r.events); finishFoot(id, r.meta); return; }
  // replay com os tempos originais, acelerado por `speed`
  let k = 0; const t0 = performance.now();
  const tick = () => {
    const now = (performance.now() - t0) * speed; const batch = [];
    while (k < r.events.length && r.events[k].t <= now) batch.push(r.events[k++]);
    if (batch.length) appendLines(id, batch);
    if (k < r.events.length) st.replayTimer = setTimeout(tick, 40); else { finishFoot(id, r.meta); card.classList.remove('replaying'); st.replayTimer = null; }
  };
  tick();
}
function stopReplay(id) { const st = cellState(id); if (st.replayTimer) { clearTimeout(st.replayTimer); st.replayTimer = null; } }

async function loadView() {
  const batch = S.view;
  const r = await api(`/api/runs?limit=500${batch ? '&batch=' + encodeURIComponent(batch) : ''}`).catch(() => ({ runs: [] }));
  const latest = new Map();
  for (const m of r.runs) if (!latest.has(m.cellId)) latest.set(m.cellId, m);
  for (const c of S.order) {
    if (c.type !== 'shell') continue;
    const st = cellState(c.id);
    if (st.status === 'running' && !batch) continue;
    const m = latest.get(c.id);
    if (!m) { st.status = 'idle'; st.meta = null; $(`[data-cell="${c.id}"] .out`).hidden = true; paintOut(c.id); continue; }
    await showRun(c.id, m.id);
    setCollapsed(c.id, S.collapsedAll || localStorage.getItem('col:' + c.id) === '1');
  }
  S.order.filter((c) => c.type === 'shell').forEach((c) => loadHistory(c.id));
}
async function loadSessions() {
  const r = await api('/api/batches').catch(() => ({ batches: [] }));
  const sel = $('#session-sel'); const cur = S.view;
  sel.innerHTML = ''; sel.append(el('option', { value: '' }, 'última de cada célula'));
  for (const b of r.batches) sel.append(el('option', { value: b.batch }, `${fmtTime(b.startedAt)} · ${b.cells} células${b.fail ? ` · ${b.fail} ✗` : ''}`));
  sel.value = cur;
}

// ---------- pods (telemetria) ----------
function paintPods() {
  for (const sec of S.rb.sections) {
    const box = $(`.rail [data-sec="${sec.id}"] .rail-pods`); if (!box) continue;
    box.innerHTML = '';
    for (const c of sec.cells) if (c.type === 'shell') box.append(el('span', { class: `pod ${cellState(c.id).status}${c.danger ? ' danger' : ''}`, title: `${c.title}${c.danger ? ' · perigosa' : ''}` }));
  }
}

// ---------- chat A2A ----------
function buildChat(card, def) {
  const agents = S.rb.chat.agents.map((id) => S.rb.agents.find((a) => a.id === id) || { id, name: id, sprite: null });
  const state = { agent: agents[0].id, ctx: {}, busy: false };
  const log = el('div', { class: 'chat-log', 'aria-live': 'polite' }, el('div', { class: 'chat-empty' }, 'escolha um agente e mande uma mensagem. vai por A2A, JSON-RPC message/send, igual ao curl da célula de cima (SendMessage no A2A 1.0).'));
  const ta = el('textarea', { rows: 1, placeholder: 'ex.: quantos pods estão fora do ar?', 'aria-label': 'mensagem' });
  const send = el('button', { class: 'op-btn op-btn--primary btn-sm' }, 'enviar');
  const chips = agents.map((a) => {
    const img = a.sprite ? el('img', { class: 'crop', src: `sprites/${a.sprite}.png`, alt: '' }) : el('span');
    return el('button', { class: 'agent-chip', role: 'radio', 'aria-checked': a.id === state.agent, 'data-agent': a.id, onclick: () => { state.agent = a.id; chips.forEach((c) => c.setAttribute('aria-checked', c.dataset.agent === a.id)); } },
      img, el('span', {}, el('span', { class: 'nm' }, a.name), el('span', { class: 'id' }, a.id)));
  });
  const add = (cls, who, text, extra) => {
    log.querySelector('.chat-empty')?.remove();
    const b = el('div', { class: `msg-b ${cls}` }, el('small', {}, who), text);
    if (extra) b.append(extra);
    log.append(b); log.scrollTop = log.scrollHeight; return b;
  };
  async function go() {
    const text = ta.value.trim(); if (!text || state.busy) return;
    const a = agents.find((x) => x.id === state.agent);
    state.busy = true; send.disabled = true; ta.value = '';
    add('me', 'você', text);
    const wait = add('', a.name, 'esperando resposta…');
    wait.append(el('span', { class: 'op-cursor' }));
    try {
      const r = await api('/api/chat', { method: 'POST', body: JSON.stringify({ agent: a.id, text, contextId: state.ctx[a.id] }) });
      if (r.contextId) state.ctx[a.id] = r.contextId;
      wait.remove();
      const raw = el('details', {}, el('summary', {}, `${r.method || 'JSON-RPC'} · HTTP ${r.httpStatus} · ${fmtDur(r.durationMs)}${r.state ? ' · ' + r.state : ''}`), el('pre', {}, `→ POST ${r.request.url}\n${JSON.stringify(r.request.body, null, 2)}\n\n← ${r.raw}`));
      const b = add(r.ok ? '' : 'err', `${a.name} · ${a.id}`, r.text, raw);
      if (/INPUT_REQUIRED/.test(r.state || '')) b.querySelector('small').append(' · aguardando você');
      if (r.tools?.length) b.insertBefore(el('div', { class: 'tools-used' }, [...r.tools.reduce((m, t) => m.set(t.name, (m.get(t.name) || 0) + 1), new Map())].map(([n, c]) => el('span', { class: 'chip live' }, c > 1 ? `${n} ×${c}` : n))), b.firstChild.nextSibling);
    } catch (e) {
      wait.remove(); add('err', a.name, e.body?.text || e.message);
    }
    state.busy = false; send.disabled = false; ta.focus();
  }
  send.addEventListener('click', go);
  ta.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); go(); } });
  card.append(el('div', { class: 'chat' }, el('div', { class: 'chat-agents', role: 'radiogroup', 'aria-label': 'agente' }, chips),
    el('div', { class: 'chat-main' }, log, el('div', { class: 'chat-form' }, ta, send))));
}

// ---------- montagem ----------
function sprite(a, scale = 1) {
  const img = el('img', { src: `sprites/${a.sprite}.png`, alt: a.name });
  img.addEventListener('load', () => { img.style.width = img.naturalWidth * scale + 'px'; img.style.height = img.naturalHeight * scale + 'px'; }, { once: true });
  return img;
}
function buildCell(def, idx, sec) {
  const st = cellState(def.id);
  const card = el('article', { class: `cell ${def.type === 'markdown' ? 'md-cell' : ''}`, 'data-cell': def.id, tabindex: 0 });
  if (def.type === 'markdown') { card.append(el('div', { class: 'md', html: md(def.text || '') })); return card; }
  const tools = el('div', { class: 'cell-tools' });
  const bar = el('div', { class: 'cell-bar' }, el('span', { class: 'cell-idx' }, `[${idx}]`), el('span', { class: 'cell-title' }, def.title || def.id));
  if (def.type === 'chat') { bar.append(el('span', { class: 'chip live' }, 'A2A')); card.append(bar); buildChat(card, def); return card; }
  if (def.danger) bar.append(el('span', { class: `chip danger-${def.danger}` }, def.danger === 'destroy' ? 'destrói' : 'escreve'));
  if (def.live) bar.append(el('span', { class: 'chip live', title: 'só lê / idempotente: validada contra o cluster' }, 'read-only'));
  const hist = el('select', { class: 'hist', 'aria-label': 'histórico de execuções', hidden: true, onchange: (e) => { if (e.target.value) showRun(def.id, e.target.value); e.target.value = ''; } });
  const rep = el('button', { class: 'ibtn', title: 'replay da última execução com os tempos originais', onclick: (e) => { const sp = Number(e.currentTarget.dataset.speed || 4); const st = cellState(def.id); if (st.runId) showRun(def.id, st.runId, { replay: true, speed: sp }); } }, '↺ replay');
  rep.dataset.speed = '4';
  const runBtn = el('button', { class: 'ibtn run', title: 'rodar (Shift+Enter)', onclick: () => clickRun(def.id) }, '▶ rodar');
  const stopBtn = el('button', { class: 'ibtn stop', hidden: true, onclick: () => stopCell(def.id) }, '■ parar');
  const fromBtn = el('button', { class: 'ibtn', title: 'rodar desta célula até o fim (para na primeira falha; pede confirmação nas perigosas)', onclick: () => runFrom(S.order.indexOf(def)) }, '▶▶ daqui');
  const copy = el('button', { class: 'ibtn', title: 'copiar comando', onclick: async (e) => { await navigator.clipboard?.writeText(def.run); e.currentTarget.textContent = 'copiado'; setTimeout(() => (e.currentTarget.textContent = 'copiar'), 1200); } }, 'copiar');
  tools.append(hist, rep, copy, fromBtn, stopBtn, runBtn);
  bar.append(el('span', { class: 'chip st-chip idle' }, 'idle'), el('span', { class: 'cell-meta' }), tools);
  card.append(bar);
  if (def.agent) {
    const a = S.rb.agents.find((x) => x.id === def.agent);
    if (a) card.append(el('div', { class: 'cell-agent' }, sprite(a, 1), el('span', {}, el('b', {}, a.name.toUpperCase()), ' · ', a.id, ' · ', a.role)));
  }
  card.append(el('pre', { class: 'code cell-code', html: `<span class="ps">$ </span>${hl(def.run.trimEnd())}` }));
  const out = el('div', { class: 'out', hidden: true },
    el('div', { class: 'out-head', onclick: () => { const c = !$('.out', card).classList.contains('collapsed'); setCollapsed(def.id, c); localStorage.setItem('col:' + def.id, c ? '1' : '0'); } },
      el('span', { class: 'twisty' }, '▾'), el('span', { class: 'what' }, 'saída'), el('span', { class: 'sp' }), el('span', {}, 'clique para recolher')),
    el('div', { class: 'out-body' }));
  card.append(out);
  card.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && e.shiftKey && e.target === card) {
      e.preventDefault(); clickRun(def.id);
      const nxt = card.nextElementSibling || card.closest('section')?.nextElementSibling?.querySelector('.cell');
      nxt?.focus();
    }
  });
  card.addEventListener('focusin', () => { document.querySelectorAll('.cell.active').forEach((c) => c.classList.remove('active')); card.classList.add('active'); });
  return card;
}

function build() {
  const rb = S.rb;
  $('#prompt-args').textContent = `--ctx ${rb.vars.CTX} --cluster ${rb.vars.CLUSTER}`;
  const chip = $('#mode-chip'); chip.textContent = rb.mode === 'dry' ? 'dry · simulado' : 'live'; chip.className = `op-kind ${rb.mode}`;
  S.order = []; S.cellDefs = new Map();
  rb.sections.forEach((s) => s.cells.forEach((c) => { S.order.push(c); S.cellDefs.set(c.id, c); }));

  const rail = $('#rail'); rail.innerHTML = '';
  for (const s of rb.sections) {
    rail.append(el('a', { class: 'rail-sec', href: `#${s.id}`, 'data-sec': s.id },
      el('img', { class: 'rail-ico', src: icon(s.icon || 'kubernetes', 24), alt: '' }),
      el('span', { class: 'rail-title' }, `${s.id.slice(1)} · ${s.title}`),
      el('span', { class: 'rail-pods' })));
  }
  rail.append(el('div', { class: 'rail-foot' },
    el('div', { class: 'legend' }, el('span', {}, el('span', { class: 'pod ok' }), 'ok'), el('span', {}, el('span', { class: 'pod fail' }), 'falhou'), el('span', {}, el('span', { class: 'pod running' }), 'rodando'), el('span', {}, el('span', { class: 'pod danger' }), 'perigosa')),
    el('p', {}, 'Shift+Enter roda a célula em foco. nada destrutivo roda sem confirmação.')));

  const main = $('#main'); main.innerHTML = '';
  const hero = el('section', { class: 'hero' },
    el('span', { class: 'op-eyebrow' }, '// SRE DAY · RUNBOOK AO VIVO'),
    el('h1', { class: 'op-display' }, rb.title),
    el('p', { class: 'op-analogy' }, 'um notebook de shell pro cluster inteiro: ', el('em', {}, 'cada célula é um comando'), ', o output aparece ao vivo e fica gravado pra replay.'),
    el('div', { class: 'cast' }, rb.agents.map((a) => el('figure', {}, sprite(a, 1), el('figcaption', {}, a.name.toUpperCase(), el('small', {}, a.role))))));
  main.append(hero);
  let n = 0;
  for (const s of rb.sections) {
    const sec = el('section', { class: 'sec', id: s.id },
      el('header', { class: 'sec-head' },
        el('span', { class: 'op-eyebrow' }, s.eyebrow || ''),
        el('h2', {}, el('img', { src: icon(s.icon || 'kubernetes', 32), alt: '' }), `${s.id.slice(1)} · ${s.title}`),
        el('p', { class: 'lede' }, s.lede || '')));
    const list = el('div', { class: 'cells' });
    for (const c of s.cells) list.append(buildCell(c, ++n, s));
    sec.append(list); main.append(sec);
  }
  paintPods();

  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { rail.querySelectorAll('a').forEach((a) => a.toggleAttribute('aria-current', a.dataset.sec === e.target.id)); } }), { rootMargin: '-30% 0px -60% 0px' });
  main.querySelectorAll('.sec').forEach((s) => io.observe(s));
}

$('#btn-runall').addEventListener('click', () => runFrom(0));
$('#runner-stop').addEventListener('click', () => { S.abortRunAll = true; S.order.filter((c) => c.type === 'shell').forEach((c) => cellState(c.id).status === 'running' && stopCell(c.id)); });
$('#btn-collapse').addEventListener('click', () => { S.collapsedAll = !S.collapsedAll; S.order.filter((c) => c.type === 'shell').forEach((c) => setCollapsed(c.id, S.collapsedAll)); });
$('#btn-prelude').addEventListener('click', () => { $('#prelude-pre').textContent = S.rb.prelude; $('#prelude-dlg').showModal(); });
$('#session-sel').addEventListener('change', async (e) => { S.view = e.target.value; await loadView(); });

(async () => {
  S.rb = await api('/api/runbook');
  build();
  await loadSessions();
  await loadView();
  // retoma células que ainda estavam rodando no servidor
  const live = await api('/api/runs?limit=50').catch(() => ({ runs: [] }));
  for (const m of live.runs.filter((x) => x.status === 'running')) showRun(m.cellId, m.id);
  if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView();
})();
