import crypto from 'node:crypto';

export function a2aBody(doc, text, contextId) {
  const c = doc.chat || {};
  const msg = c.protocol === 'v0.3'
    ? { kind: 'message', messageId: crypto.randomUUID(), role: 'user', parts: [{ kind: 'text', text }] }
    : { messageId: crypto.randomUUID(), role: 'ROLE_USER', parts: [{ text }] };
  if (contextId) msg.contextId = contextId;
  return { jsonrpc: '2.0', id: crypto.randomUUID(), method: 'message/send', params: { message: msg } };
}