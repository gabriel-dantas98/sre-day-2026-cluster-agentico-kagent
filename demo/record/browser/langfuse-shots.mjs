// Prints do Langfuse (1600x900, escuro) com o usuário do headless init.
// Credenciais vêm do ambiente (LANGFUSE_EMAIL/LANGFUSE_PASSWORD), lidos do SSM pelo wrapper; nunca aparecem na tela.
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
await page.goto(`${BASE}/auth/sign-in`);
await page.fill('input[type=email], input[name=email]', process.env.LANGFUSE_EMAIL);
await page.fill('input[type=password]', process.env.LANGFUSE_PASSWORD);
await page.click('button[type=submit]');
await page.waitForURL(/\/(project|organization)\//, { timeout: 60000 });
await page.goto(`${BASE}/project/${PROJECT}/traces`);
await wait(8000);
await page.screenshot({ path: OUT + '01-traces-lista.png' });
// traces das duas conversas do passo 5 (ids via API v2/observations, filtro name~invoke_agent)
const [READ, EXEC] = [process.env.TRACE_READ, process.env.TRACE_EXEC];
const open = async (id, file) => { await page.goto(`${BASE}/project/${PROJECT}/traces/${id}`); await wait(8000); await page.screenshot({ path: OUT + file }); };
const node = async (re, file) => {
  const n = page.getByText(re).first();
  if (await n.count()) { await n.click(); await wait(3500); await page.screenshot({ path: OUT + file }); return true; }
  return false;
};
await open(READ, '02-trace-leitura.png');
await node(/^generate_content/, '03-generation-tokens-custo.png');
await open(EXEC, '04-trace-execucao.png');
await node(/^k8s_scale|execute_tool k8s_scale/, '05-tool-call-k8s-scale.png');
await browser.close();
console.log('ok', page.url());
