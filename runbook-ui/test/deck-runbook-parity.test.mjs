import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { checkDeckRunbookParity } from '../lib/deck-runbook-parity.mjs';

const REPO = path.resolve(path.dirname(path.dirname(fileURLToPath(import.meta.url))), '..');

test('deck ↔ runbook: todas as refs run: dos slides existem no runbook', () => {
  const r = checkDeckRunbookParity(REPO);
  if (!r.ok) {
    const lines = r.missing.map(({ slide, ref }) => `  ${slide}: run '${ref}'`);
    assert.fail(`paridade deck ↔ runbook: FALHOU\n${lines.join('\n')}`);
  }
  assert.ok(r.cellCount >= 10);
});

test('checkDeckRunbookParity reporta ref ausente (fixture sintética)', () => {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'parity-'));
  try {
    fs.mkdirSync(path.join(root, 'runbook-ui'), { recursive: true });
    fs.mkdirSync(path.join(root, 'slides', 'deck', 'slides'), { recursive: true });
    fs.writeFileSync(
      path.join(root, 'runbook-ui', 'runbook.yaml'),
      `title: t
sections:
  - id: s1
    cells:
      - id: exists
        run: echo ok
`,
    );
    fs.writeFileSync(
      path.join(root, 'slides', 'deck', 'slides', '01-demo.md'),
      `---
run: exists, ghost-cell
---
`,
    );
    const r = checkDeckRunbookParity(root);
    assert.equal(r.ok, false);
    assert.deepEqual(r.missing, [{ slide: '01-demo.md', ref: 'ghost-cell' }]);
  } finally {
    fs.rmSync(root, { recursive: true, force: true });
  }
});