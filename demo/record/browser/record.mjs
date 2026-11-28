// Grava os trechos de navegador da demo (1920x1080, tema escuro) com Playwright.
//   node record.mjs argo     -> argo-ui em http://localhost:8090 (port-forward já aberto)
//   node record.mjs kagent   -> kagent UI (KAGENT_URL), lista de agentes e o primeiro-agente
import { chromium } from 'playwright';
import fs from 'node:fs';
const which = process.argv[2] || 'argo';
const OUT = new URL('../out/', import.meta.url).pathname;
fs.mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || 'chrome' }); // usa o Chrome instalado
const ctx = await browser.newContext({ viewport: { width: 1920, height: 1080 }, colorScheme: 'dark',
  recordVideo: { dir: OUT + `raw-${which}`, size: { width: 1920, height: 1080 } } });
const page = await ctx.newPage();
const wait = (ms) => page.waitForTimeout(ms);
if (which === 'argo') {
  await page.goto(process.env.ARGO_UI || 'http://localhost:8090');
  await wait(3500);
  await page.click('#go');
  await page.waitForSelector('.ev', { timeout: 30000 });
  await wait(1500);
  await page.screenshot({ path: OUT + 'argo-ui-pensando.png' });
  await page.waitForSelector('.ev.respondido, .ev.erro', { timeout: 180000 });
  await wait(6000);
  await page.screenshot({ path: OUT + 'argo-ui-respondido.png' });
} else {
  const base = process.env.KAGENT_URL || 'https://kagent.sre-day.gdantas.com.br';
  await page.goto(base); await wait(4000);
  await page.screenshot({ path: OUT + 'kagent-agentes.png' });
  // abre a conversa do passo 5 (leitura + execução) pelo card "Recent agent chat sessions"
  const sess = page.getByText(process.env.SESSION_TEXT || 'quais pods rodam').first();
  if (await sess.count()) { await sess.click(); await wait(7000); }
  await page.screenshot({ path: OUT + 'kagent-conversa-primeiro-agente.png' });
  await page.mouse.wheel(0, 2000); await wait(3000);
  await wait(2000);
}
await ctx.close(); await browser.close();
const dir = OUT + `raw-${which}`; const f = fs.readdirSync(dir).find((x) => x.endsWith('.webm'));
fs.renameSync(`${dir}/${f}`, OUT + `browser-${which}.webm`); fs.rmSync(dir, { recursive: true });
console.log('ok', OUT + `browser-${which}.webm`);
