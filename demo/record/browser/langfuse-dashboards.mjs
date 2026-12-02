// Prints dos dashboards nativos do Langfuse (1600x900, escuro).
// Credenciais: LANGFUSE_EMAIL / LANGFUSE_PASSWORD (SSM), nunca na tela.
// DASHBOARD_ID: id do dashboard "Custos por agente e sessão".
import { chromium } from 'playwright';
import fs from 'node:fs';
const BASE = process.env.LANGFUSE_URL || 'https://langfuse.sre-day.gdantas.com.br';
const PROJECT = process.env.LANGFUSE_PROJECT || 'sre-day-kagent';
const OUT = process.env.OUT || new URL('../out/langfuse/', import.meta.url).pathname;
fs.mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({ channel: process.env.PW_CHANNEL || 'chrome' });
const ctx = await browser.newContext({ viewport: { width: 1600, height: 900 }, colorScheme: 'dark' });
const page = await ctx.newPage();
const wait = (ms) => page.waitForTimeout(ms);
const shot = async (file) => { await wait(5000); await page.screenshot({ path: OUT + file, fullPage: false }); };

await page.goto(`${BASE}/auth/sign-in`);
await page.fill('input[type=email], input[name=email]', process.env.LANGFUSE_EMAIL);
await page.fill('input[type=password]', process.env.LANGFUSE_PASSWORD);
await page.click('button[type=submit]');
await page.waitForURL(/\/(project|organization)\//, { timeout: 60000 });

await page.goto(`${BASE}/project/${PROJECT}`);
await shot('06-home-dashboard.png');

await page.goto(`${BASE}/project/${PROJECT}/sessions`);
await wait(3000);
const cols = page.getByRole('button', { name: /columns/i });
if (await cols.count()) {
  await cols.click(); await wait(800);
  for (const label of ['Total Cost', 'Total Tokens', 'Input Tokens', 'Output Tokens']) {
    const opt = page.getByText(label, { exact: true }).first();
    if (await opt.count()) await opt.click();
  }
  await page.keyboard.press('Escape'); await wait(800);
}
await shot('07-sessions.png');

await page.goto(`${BASE}/project/${PROJECT}/users`);
await shot('08-users.png');

const dash = process.env.DASHBOARD_ID;
if (dash) {
  await page.goto(`${BASE}/project/${PROJECT}/dashboards/${dash}`);
  await shot('09-dashboard-custo-agente-sessao.png');
  await page.mouse.wheel(0, 1600); await wait(4000);
  await shot('10-dashboard-tempo-latencia.png');
} else {
  await page.goto(`${BASE}/project/${PROJECT}/dashboards`);
  await shot('09-dashboards-lista.png');
  const tile = page.getByText(/Custos por agente/i).first();
  if (await tile.count()) { await tile.click(); await shot('09-dashboard-custo-agente-sessao.png'); }
}
await browser.close();
console.log('ok dashboards');
