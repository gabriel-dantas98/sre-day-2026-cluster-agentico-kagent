import assert from 'node:assert/strict';
import { test } from 'node:test';
import { cellsFromDoc } from '../lib/runbook-cells.mjs';

test('cellsFromDoc infere type shell vs markdown', () => {
  const cells = cellsFromDoc({
    sections: [{
      id: 's1',
      cells: [
        { id: 'a', run: 'echo hi' },
        { id: 'b', title: 'note' },
        { id: 'c', type: 'chat', agent: 'x' },
      ],
    }],
  });
  assert.equal(cells[0].type, 'shell');
  assert.equal(cells[1].type, 'markdown');
  assert.equal(cells[2].type, 'chat');
  assert.equal(cells[0].section, 's1');
});

test('cellsFromDoc rejeita id duplicado e célula sem id', () => {
  assert.throws(
    () => cellsFromDoc({ sections: [{ id: 's', cells: [{ id: 'x' }, { id: 'x' }] }] }),
    /id duplicado/,
  );
  assert.throws(
    () => cellsFromDoc({ sections: [{ id: 's', cells: [{ run: 'echo' }] }] }),
    /sem id/,
  );
  assert.throws(
    () => cellsFromDoc({ sections: [{ cells: [{ id: 'x' }] }] }, { requireSectionId: true }),
    /seção sem id/,
  );
});

/** Réplica do loop em server.mjs @ 167e826 (sem validação de sec.id). */
function cellsFromDocServer167e826(doc) {
  const seen = new Set();
  const cells = [];
  for (const sec of doc.sections || []) {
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

test('cellsFromDoc sem requireSectionId aceita seção com id falsy (paridade server 167e826)', () => {
  const cases = [
    { sections: [{ cells: [{ id: 'no-sec-id', run: 'echo a' }] }] },
    { sections: [{ id: '', cells: [{ id: 'empty-sec-id', title: 't' }] }] },
    { sections: [{ id: 0, cells: [{ id: 'zero-sec-id', type: 'chat', agent: 'a' }] }] },
  ];
  for (const doc of cases) {
    const expected = cellsFromDocServer167e826(structuredClone(doc));
    const got = cellsFromDoc(structuredClone(doc));
    assert.deepEqual(got, expected);
  }
  assert.throws(
    () => cellsFromDoc({ sections: [{ cells: [{ id: 'x' }] }] }, { requireSectionId: true }),
    /seção sem id/,
  );
});
