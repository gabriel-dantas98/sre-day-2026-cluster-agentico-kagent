// Paridade slides/deck ↔ runbook.yaml — mesma fonte de ids que o server (cellsFromDoc).
import fs from 'node:fs';
import path from 'node:path';
import YAML from 'yaml';
import { cellsFromDoc } from './runbook-cells.mjs';
import { runRefsFromSlideMarkdown } from './slide-run-refs.mjs';

/**
 * @param {string} repoRoot diretório raiz do repositório
 * @returns {{ ok: boolean; missing: Array<{ slide: string; ref: string }>; cellCount: number }}
 */
export function checkDeckRunbookParity(repoRoot) {
  const runbookFile = path.join(repoRoot, 'runbook-ui', 'runbook.yaml');
  const slidesDir = path.join(repoRoot, 'slides', 'deck', 'slides');
  if (!fs.existsSync(runbookFile)) {
    throw new Error(`runbook ausente: ${runbookFile}`);
  }
  const doc = YAML.parse(fs.readFileSync(runbookFile, 'utf8'));
  const cells = new Set(cellsFromDoc(doc).map((c) => c.id));
  if (cells.size === 0) throw new Error('nenhuma célula encontrada no runbook');

  const missing = [];
  for (const name of fs.readdirSync(slidesDir).sort()) {
    if (!name.endsWith('.md') || name.startsWith('_')) continue;
    const text = fs.readFileSync(path.join(slidesDir, name), 'utf8');
    for (const ref of runRefsFromSlideMarkdown(text)) {
      if (!cells.has(ref)) missing.push({ slide: name, ref });
    }
  }
  return { ok: missing.length === 0, missing, cellCount: cells.size };
}