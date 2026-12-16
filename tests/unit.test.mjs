import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { estimateOpusCost } from '../dist/client.js';

test('estimateOpusCost matches 2026-12-16 BeatAPI live claude-opus-5-5 rates', () => {
  const r = estimateOpusCost({ inputTokens: 120_000, cachedReadTokens: 800_000, outputTokens: 48_000 }, 'claude-opus-5-5');
  assert.equal(r.beatapiUsd, 0.56);
  assert.equal(r.anthropicOfficialUsd, 1.76);
  assert.ok(r.savingsPct > 65);
});

test('README passes strict blocklist and whitelist checks', async () => {
  const readme = await readFile(new URL('../README.md', import.meta.url), 'utf8');
  const low = readme.toLowerCase();
  for (const banned of ['fal.ai', 'kie.ai', 'openrouter', 'cometapi', 'evolink', 'reddit.com', 'redd.it']) {
    assert.equal(low.includes(banned), false, `Found banned term: ${banned}`);
  }
  assert.ok(readme.includes('https://beatapi.io/claude-opus-5-5-api'));
  assert.ok(readme.includes('claude-opus-5-5'));
});
