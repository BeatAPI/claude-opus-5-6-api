import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { DEFAULT_BASE_URL, DEFAULT_MODEL, estimateOpusCost } from '../dist/client.js';

test('estimateOpusCost matches 2026-12-22 BeatAPI LIVE 5.6 rates', () => {
  assert.equal(DEFAULT_MODEL, 'claude-opus-5-6');
  assert.equal(DEFAULT_BASE_URL, 'https://direct.beatapi.io');

  const opus = estimateOpusCost({ inputTokens: 120_000, cachedReadTokens: 800_000, outputTokens: 48_000 });
  assert.equal(opus.model, 'claude-opus-5-6');
  assert.equal(opus.beatapiUsd, 0.56);
  assert.equal(opus.anthropicOfficialUsd, 1.76);
  assert.ok(opus.savingsPct > 65);

  const sonnet = estimateOpusCost(
    { inputTokens: 120_000, cachedReadTokens: 800_000, outputTokens: 48_000 },
    'claude-sonnet-5-6',
  );
  assert.equal(sonnet.model, 'claude-sonnet-5-6');
  assert.equal(sonnet.beatapiUsd, 0.308);
  assert.equal(sonnet.anthropicOfficialUsd, 0.88);
  assert.equal(sonnet.savingsPct, 65);
});

test('README passes strict blocklist and LIVE link checks', async () => {
  const readme = await readFile(new URL('../README.md', import.meta.url), 'utf8');
  const low = readme.toLowerCase();
  for (const banned of ['fal.ai', 'kie.ai', 'openrouter', 'cometapi', 'evolink', 'reddit.com', 'redd.it']) {
    assert.equal(low.includes(banned), false, `Found banned term: ${banned}`);
  }
  assert.ok(readme.includes('https://beatapi.io/claude-opus-5-6-api'));
  assert.ok(readme.includes('https://docs.beatapi.io/api-reference/text-api/claude-messages'));
  assert.ok(readme.includes('claude-opus-5-6'));
  assert.ok(readme.includes('claude-sonnet-5-6'));
});
