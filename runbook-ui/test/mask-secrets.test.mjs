import assert from 'node:assert/strict';
import { afterEach, test } from 'node:test';
import { mask } from '../lib/mask-secrets.mjs';

const ENV_KEYS = ['TEST_ESCOUTEIRO_DEMO_SECRET'];

/** JWT-shaped string for mask tests only — built at runtime so scanners skip a static secret. */
function fixtureJwtLine() {
  const b64url = (value) => Buffer.from(JSON.stringify(value)).toString('base64url');
  const token = [
    b64url({ alg: 'none', typ: 'JWT', fixture: 'mask-secrets-test' }),
    b64url({ sub: 'test-only', purpose: 'scanner-safe-fixture' }),
    b64url({ sig: 'not-a-real-signature' }),
  ].join('.');
  return `jwt ${token}`;
}

afterEach(() => {
  for (const k of ENV_KEYS) delete process.env[k];
});

test('mask redige padrões conhecidos em texto', () => {
  const sample = [
    'key AKIA0123456789ABCDEF vazou',
    'openai sk-proj-abcdefghijklmnopqrstuvwxyz',
    'anthropic sk-ant-api03-abcdefghijklmnopqrstuvwxyz',
    'github ghp_12345678901234567890123456789012',
    fixtureJwtLine(),
    'aws_secret_access_key = wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY',
    'MY_API_TOKEN=super-secret-value-here',
  ].join('\n');
  const out = mask(sample);
  assert.match(out, /AKIA\*+/);
  assert.match(out, /sk-\*\*\*/);
  assert.match(out, /sk-ant-\*\*\*/);
  assert.match(out, /gh\*_\*\*\*/);
  assert.match(out, /jwt\.\*\*\*/);
  assert.match(out, /aws_secret_access_key = \*\*\*/);
  assert.match(out, /MY_API_TOKEN=\*\*\*/);
  assert.doesNotMatch(out, /AKIA0123456789ABCDEF/);
  assert.doesNotMatch(out, /super-secret-value-here/);
});

test('mask substitui valores de variáveis de ambiente com nome sensível', () => {
  const leaked = 'escoteiro-leak-value-9chars';
  process.env.TEST_ESCOUTEIRO_DEMO_SECRET = leaked;
  assert.equal(mask(`stdout: ${leaked} ok`), 'stdout: *** ok');
});

test('mask preserva texto inócuo', () => {
  const plain = 'kubectl get pods -n demo\nnginx: 200 OK';
  assert.equal(mask(plain), plain);
});