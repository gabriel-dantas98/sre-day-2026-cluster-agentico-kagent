import assert from 'node:assert/strict';
import { afterEach, describe, it } from 'node:test';
import { mask, stripAnsi } from '../lib/mask.mjs';

const envSnapshot = { ...process.env };

afterEach(() => {
  process.env = { ...envSnapshot };
});

describe('mask', () => {
  it('mascara sk-ant e sk-openai', () => {
    assert.equal(mask('token sk-ant-api03-abcdefghijklmnopqrstuvwxyz'), 'token sk-ant-***');
    assert.equal(mask('export sk-proj-abcdefghijklmnopqrstuvwxyz123456'), 'export sk-***');
  });

  it('mascara AKIA e github token', () => {
    assert.equal(mask('AKIAIOSFODNN7EXAMPLE'), 'AKIA****************');
    assert.equal(mask('token ghp_abcdefghijklmnopqrstuvwxyz1234567890ab'), 'token gh*_***');
  });

  it('mascara linha KEY=valor', () => {
    assert.equal(mask('OPENAI_API_KEY=super-secret-value-here\n'), 'OPENAI_API_KEY=***\n');
  });

  it('substitui valor literal de variável de ambiente sensível', () => {
    process.env.RUNBOOK_DEMO_SECRET = 'needle-in-haystack-42';
    assert.equal(mask('log: needle-in-haystack-42 done'), 'log: *** done');
  });
});

describe('stripAnsi', () => {
  it('remove códigos de cor', () => {
    assert.equal(stripAnsi('\x1b[31mFAIL\x1b[0m'), 'FAIL');
  });
});