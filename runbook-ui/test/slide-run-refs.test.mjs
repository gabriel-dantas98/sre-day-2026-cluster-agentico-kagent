import assert from 'node:assert/strict';
import { test } from 'node:test';
import { runRefsFromSlideMarkdown } from '../lib/slide-run-refs.mjs';

test('runRefsFromSlideMarkdown lê run: simples e listas', () => {
  const md = `---
title: x
run: a2a-send
---
corpo`;
  assert.deepEqual(runRefsFromSlideMarkdown(md), ['a2a-send']);
  const multi = `---
run: apply-bug-agent, agents-ready
---
`;
  assert.deepEqual(runRefsFromSlideMarkdown(multi), ['apply-bug-agent', 'agents-ready']);
  const semi = `---
run: promql; alert-fire
---
`;
  assert.deepEqual(runRefsFromSlideMarkdown(semi), ['promql', 'alert-fire']);
});

test('runRefsFromSlideMarkdown ignora slides sem frontmatter', () => {
  assert.deepEqual(runRefsFromSlideMarkdown('# só corpo\n'), []);
  assert.deepEqual(runRefsFromSlideMarkdown('---\nsem fechamento\n'), []);
});