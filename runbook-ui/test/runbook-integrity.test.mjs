// Validação estática do runbook.yaml — sem subir servidor nem cluster.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { test } from 'node:test';
import YAML from 'yaml';

const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const RUNBOOK_FILE = path.join(ROOT, 'runbook.yaml');

function loadCells(doc) {
  const seen = new Set();
  const cells = [];
  for (const sec of doc.sections || []) {
    if (!sec.id) throw new Error(`seção sem id: ${JSON.stringify(sec).slice(0, 80)}`);
    for (const c of sec.cells || []) {
      if (!c.id) throw new Error(`célula sem id na seção ${sec.id}`);
      if (seen.has(c.id)) throw new Error(`id duplicado: ${c.id}`);
      seen.add(c.id);
      const type = c.type || (c.run ? 'shell' : 'markdown');
      cells.push({ ...c, type, section: sec.id });
    }
  }
  return cells;
}

test('runbook.yaml existe e parseia', () => {
  assert.ok(fs.existsSync(RUNBOOK_FILE), RUNBOOK_FILE);
  const doc = YAML.parse(fs.readFileSync(RUNBOOK_FILE, 'utf8'));
  assert.equal(typeof doc.title, 'string');
  assert.ok(Array.isArray(doc.sections) && doc.sections.length > 0);
});

test('ids de célula únicos; shell tem run; chat referencia agentes declarados', () => {
  const doc = YAML.parse(fs.readFileSync(RUNBOOK_FILE, 'utf8'));
  const cells = loadCells(doc);

  const agentIds = new Set((doc.agents || []).map((a) => a.id));
  const chatAgents = new Set(doc.chat?.agents || []);

  for (const id of chatAgents) {
    assert.ok(agentIds.has(id), `chat.agents referencia agente ausente em agents[]: ${id}`);
  }

  for (const c of cells) {
    if (c.type === 'shell') {
      assert.ok(c.run && String(c.run).trim(), `célula shell ${c.id} sem run`);
    }
    if (c.type === 'chat' && c.agent) {
      assert.ok(
        chatAgents.has(c.agent) || agentIds.has(c.agent),
        `célula chat ${c.id}: agent ${c.agent} não está em chat.agents nem agents[]`,
      );
    }
    if (c.danger && !['apply', 'destroy'].includes(c.danger)) {
      assert.fail(`célula ${c.id}: danger inválido ${c.danger}`);
    }
  }

  assert.ok(cells.length >= 10, 'runbook parece curto demais');
});