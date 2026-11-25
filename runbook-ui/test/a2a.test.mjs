import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import { a2aBody } from '../lib/a2a.mjs';

describe('a2aBody', () => {
  it('monta json-rpc v0.3', () => {
    const body = a2aBody({ chat: { protocol: 'v0.3' } }, 'oi', 'ctx-1');
    assert.equal(body.method, 'message/send');
    assert.equal(body.params.message.kind, 'message');
    assert.equal(body.params.message.contextId, 'ctx-1');
    assert.deepEqual(body.params.message.parts, [{ kind: 'text', text: 'oi' }]);
  });

  it('monta payload legado sem v0.3', () => {
    const body = a2aBody({ chat: {} }, 'ping', null);
    assert.equal(body.params.message.role, 'ROLE_USER');
    assert.equal(body.params.message.contextId, undefined);
    assert.deepEqual(body.params.message.parts, [{ text: 'ping' }]);
  });
});