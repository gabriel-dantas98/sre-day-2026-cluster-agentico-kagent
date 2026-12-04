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
    () => cellsFromDoc({ sections: [{ cells: [{ id: 'x' }] }] }),
    /seção sem id/,
  );
});