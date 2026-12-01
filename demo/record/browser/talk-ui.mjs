// Grava a parte de UI da talk-demo (1920x1080, tema escuro):
//   node talk-ui.mjs probe     -> só abre a UI e tira prints (descobrir seletores)
//   node talk-ui.mjs kagent    -> dashboard + agentes criados + chat (3 perguntas)
//   node talk-ui.mjs kagent-q3 -> só a pergunta do deploy (recorte v2.1)
//   node talk-ui.mjs palestra  -> a página pública (depois do deploy)
//   node talk-ui.mjs langfuse  -> traces das mensagens (LANGFUSE_EMAIL/PASSWORD no env, nunca na tela)
import { chromium } from 'playwright';
import fs from 'node:fs';
import dns from 'node:dns/promises';

const which = process.argv[2] || 'kagent';
const OUT = process.env.OUT || new URL('../out/', import.meta.url).pathname;
fs.mkdirSync(OUT, { recursive: true });
const wait = (page, ms) => page.waitForTimeout(ms);

async function launch(extraArgs = []) {
  const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || 'chrome', args: extraArgs });
  const ctx = await browser.newContext({
    viewport: { width: 1920, height: 1080 }, colorScheme: 'dark',
    recordVideo: { dir: OUT + `raw-${which}`, size: { width: 1920, height: 1080 } },
    ignoreHTTPSErrors: true,
  });
  return { browser, ctx, page: await ctx.newPage() };
}

async function save(ctx, browser, name) {
  await ctx.close(); await browser.close();
  const dir = OUT + `raw-${name}`;
  if (!fs.existsSync(dir)) return;
  const f = fs.readdirSync(dir).find((x) => x.endsWith('.webm'));
  if (f) {
    fs.renameSync(`${dir}/${f}`, OUT + `browser-${name}.webm`);
    console.log('ok', OUT + `browser-${name}.webm`);
  }
  fs.rmSync(dir, { recursive: true, force: true });
}

async function waitUntilIdle(page, beforeLen, timeout = 240000) {
  // Send fica disabled com o input vazio (depois da resposta) — não dá para
  // usar isEnabled() como sinal de término.
  const start = Date.now();
  let lastLen = beforeLen;
  let stableMs = 0;
  let sawGrowth = false;
  while (Date.now() - start < timeout) {
    const len = await page.evaluate(() => document.body.innerText.length);
    const stopVisible = await page.getByRole('button', { name: /^(Stop|Cancel)$/i }).count();
    if (len > lastLen + 20) {
      sawGrowth = true;
      stableMs = 0;
      lastLen = len;
    } else {
      stableMs += 1000;
    }
    if (sawGrowth && stableMs >= 2500 && !stopVisible) return;
    await wait(page, 1000);
  }
  throw new Error('timeout waiting for agent reply');
}

if (which === 'probe') {
  const { browser, ctx, page } = await launch();
  try {
    await page.goto(process.env.KAGENT_URL || 'https://kagent.sre-day.gdantas.com.br');
    await wait(page, 4000);
    await page.screenshot({ path: OUT + 'probe-home.png' });
    const agents = page.getByRole('link', { name: /agents/i }).or(page.getByText('Agents', { exact: true }));
    if (await agents.count()) { await agents.first().click(); await wait(page, 3000); }
    await page.screenshot({ path: OUT + 'probe-agents.png' });
    const first = page.getByText('primeiro-agente').first();
    if (await first.count()) { await first.click(); await wait(page, 4000); }
    await page.screenshot({ path: OUT + 'probe-primeiro.png' });
    const html = await page.content();
    fs.writeFileSync(OUT + 'probe-dom.html', html.slice(0, 80000));
  } finally {
    await save(ctx, browser, 'probe');
  }

} else if (which === 'kagent') {
  const { browser, ctx, page } = await launch();
  try {
    const base = process.env.KAGENT_URL || 'https://kagent.sre-day.gdantas.com.br';
    const clickNav = async (label) => {
      await page.getByText(label, { exact: true }).first().click();
      await wait(page, 2500);
    };
    await page.goto(base); await wait(page, 4000);
    await page.screenshot({ path: OUT + 'talk-kagent-home.png' });
    await clickNav('Agents');
    await page.screenshot({ path: OUT + 'talk-kagent-agentes.png' });
    await clickNav('Models');
    await page.screenshot({ path: OUT + 'talk-kagent-models.png' });
    await clickNav('MCP Servers');
    await page.screenshot({ path: OUT + 'talk-kagent-mcp.png' });
    await clickNav('Agents');
    await page.getByText('primeiro-agente').first().click();
    await wait(page, 2500);
    const newChat = page.getByText('New chat', { exact: true }).first();
    if (await newChat.count()) { await newChat.click(); await wait(page, 1500); }
    await page.screenshot({ path: OUT + 'talk-kagent-chat-vazio.png' });

    const questions = [
      'quais nodes estão Ready e o que tem no namespace demo-palestra (pods, deployments, services)? só leitura.',
      'quais tools o MCP primeiro-tools te oferece? lista só os nomes, sem consultar o cluster.',
      'sobe um nginx no demo-palestra com uma página da palestra do Gabriel no SRE Day e publica em https://palestra.sre-day.gdantas.com.br usando o IngressClass alb-public.',
    ];
    const sendOne = async (q, idx) => {
      console.error('enviando Q' + idx);
      const input = page.getByPlaceholder(/Ask the agent something/i);
      await input.click();
      await input.fill(q);
      await wait(page, 400);
      const beforeLen = await page.evaluate(() => document.body.innerText.length);
      await page.getByRole('button', { name: /^Send$/i }).click();
      await wait(page, 2000);
      try {
        await waitUntilIdle(page, beforeLen, 480000);
      } catch (e) {
        await page.screenshot({ path: OUT + `talk-kagent-q${idx}-timeout.png` });
        throw e;
      }
      await page.getByPlaceholder(/Ask the agent something/i).scrollIntoViewIfNeeded();
      await wait(page, 1500);
      await page.screenshot({ path: OUT + `talk-kagent-q${idx}.png` });
      console.error('ok Q' + idx);
    };
    for (let i = 0; i < questions.length; i++) await sendOne(questions[i], i + 1);
    await wait(page, 4000);
  } finally {
    await save(ctx, browser, 'kagent');
  }
} else if (which === 'kagent-q3') {
  const { browser, ctx, page } = await launch();
  try {
    const base = process.env.KAGENT_URL || 'https://kagent.sre-day.gdantas.com.br';
    await page.goto(base, { waitUntil: 'domcontentloaded', timeout: 60000 }); await wait(page, 3000);
    await page.getByText('Agents', { exact: true }).first().click();
    await wait(page, 2000);
    await page.getByText('primeiro-agente').first().click();
    await wait(page, 2500);
    const newChat = page.getByText('New chat', { exact: true }).first();
    if (await newChat.count()) { await newChat.click(); await wait(page, 1500); }
    const q = 'sobe um nginx no demo-palestra com uma página da palestra do Gabriel no SRE Day e publica em https://palestra.sre-day.gdantas.com.br usando o IngressClass alb-public. usa a skill palestra-page.';
    console.error('enviando Q3');
    const input = page.getByPlaceholder(/Ask the agent something/i);
    await input.click();
    await input.fill(q);
    await wait(page, 400);
    const beforeLen = await page.evaluate(() => document.body.innerText.length);
    await page.getByRole('button', { name: /^Send$/i }).click();
    await wait(page, 2000);
    await waitUntilIdle(page, beforeLen, 480000);
    await page.getByPlaceholder(/Ask the agent something/i).scrollIntoViewIfNeeded();
    await wait(page, 2500);
    await page.screenshot({ path: OUT + 'talk-kagent-q3.png' });
    console.error('ok Q3');
    await wait(page, 4000);
  } finally {
    await save(ctx, browser, 'kagent-q3');
  }
} else if (which === 'palestra') {
  const resolver = dns.getServers();
  dns.setServers(['8.8.8.8', '1.1.1.1']);
  let ips = [];
  for (let i = 0; i < 24 && !ips.length; i++) {
    try { ips = await dns.resolve4('palestra.sre-day.gdantas.com.br'); } catch {}
    if (!ips.length) await new Promise((r) => setTimeout(r, 5000));
  }
  dns.setServers(resolver);
  const args = ips.length ? [`--host-resolver-rules=MAP palestra.sre-day.gdantas.com.br ${ips[0]}`] : [];
  if (ips.length) console.log('palestra A', ips[0]);
  const { browser, ctx, page } = await launch(args);
  try {
    await page.goto('https://palestra.sre-day.gdantas.com.br', { waitUntil: 'networkidle', timeout: 60000 });
    await wait(page, 4000);
    await page.screenshot({ path: OUT + 'talk-palestra.png' });
    await wait(page, 5000);
  } finally {
    await save(ctx, browser, 'palestra');
  }
} else if (which === 'langfuse') {
  if (!process.env.LANGFUSE_EMAIL || !process.env.LANGFUSE_PASSWORD) {
    console.error('LANGFUSE_EMAIL e LANGFUSE_PASSWORD precisam estar no env (SSM, nunca no git)');
    process.exit(1);
  }
  const { browser, ctx, page } = await launch();
  try {
    const BASE = process.env.LANGFUSE_URL || 'https://langfuse.sre-day.gdantas.com.br';
    const PROJECT = process.env.LANGFUSE_PROJECT || 'sre-day-kagent';
    await page.goto(`${BASE}/auth/sign-in`);
    await page.fill('input[type=email], input[name=email]', process.env.LANGFUSE_EMAIL);
    await page.fill('input[type=password]', process.env.LANGFUSE_PASSWORD);
    await page.click('button[type=submit]');
    await page.waitForURL(/\/(project|organization)\//, { timeout: 60000 });
    await page.goto(`${BASE}/project/${PROJECT}/traces`);
    await wait(page, 6000);
    // Filtra as generations do modelo (as 3 mensagens da demo aparecem como generate_content)
    const nameFilter = page.getByText(/generate_content/).first();
    if (await nameFilter.count()) { await nameFilter.click(); await wait(page, 4000); }
    await page.screenshot({ path: OUT + 'talk-langfuse-lista.png' });
    const row = page.locator('table tbody tr', { hasText: /primeiro-agente/ }).first();
    if (await row.count()) { await row.click(); await wait(page, 7000); }
    else { await page.locator('table tbody tr').first().click(); await wait(page, 7000); }
    await page.screenshot({ path: OUT + 'talk-langfuse-detalhe.png' });
    // Árvore: abre a generation (tokens/custo), não o span de MCP/TaskStore
    const gen = page.getByText(/generate_content/).first();
    if (await gen.count()) { await gen.click(); await wait(page, 3500); }
    await page.screenshot({ path: OUT + 'talk-langfuse-generation.png' });
    await wait(page, 4000);
  } finally {
    await save(ctx, browser, 'langfuse');
  }
} else {
  console.error('uso: node talk-ui.mjs probe|kagent|palestra|langfuse');
  process.exit(1);
}
