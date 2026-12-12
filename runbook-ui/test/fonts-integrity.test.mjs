import assert from 'node:assert/strict';
import path from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import {
  assertFontCssRefsExist,
  assertNoDuplicateFontBinaries,
} from '../lib/fonts-integrity.mjs';

const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const REPO = path.resolve(ROOT, '..');

test('runbook-ui: sem .woff2 byte-idênticos com nomes diferentes', () => {
  const fontsDir = path.join(ROOT, 'public', 'fonts');
  assert.doesNotThrow(() => assertNoDuplicateFontBinaries(fontsDir));
});

test('runbook-ui: fonts.css referencia apenas arquivos existentes', () => {
  const fontsDir = path.join(ROOT, 'public', 'fonts');
  const cssPath = path.join(fontsDir, 'fonts.css');
  assert.doesNotThrow(() => assertFontCssRefsExist(fontsDir, cssPath));
});

test('deck: sem .woff2 byte-idênticos com nomes diferentes', () => {
  const fontsDir = path.join(REPO, 'slides', 'deck', 'fonts');
  assert.doesNotThrow(() => assertNoDuplicateFontBinaries(fontsDir));
});