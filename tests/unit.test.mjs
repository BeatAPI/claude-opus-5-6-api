import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { DEFAULT_BASE_URL, DEFAULT_MODEL, estimateOpusCost } from '../dist/client.js';
import { classifyClaudeModels } from '../node/probe.mjs';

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

test('node/probe.mjs separates exact claude-opus-5-6 and claude-sonnet-5-6 across 4 regression cases', () => {
  const onlyOpus = classifyClaudeModels(['claude-opus-5-6', 'claude-opus-5-5']);
  assert.equal(onlyOpus.opus_5_6_detected, true);
  assert.equal(onlyOpus.sonnet_5_6_detected, false);
  assert.deepEqual(onlyOpus.opus_5_6_models, ['claude-opus-5-6']);
  assert.deepEqual(onlyOpus.sonnet_5_6_models, []);
  assert.equal(onlyOpus.recommended_model, 'claude-opus-5-6');
  assert.equal(onlyOpus.default_model, 'claude-opus-5-6');

  const onlySonnet = classifyClaudeModels(['claude-sonnet-5-6', 'claude-opus-5-5']);
  assert.equal(onlySonnet.opus_5_6_detected, false);
  assert.equal(onlySonnet.sonnet_5_6_detected, true);
  assert.deepEqual(onlySonnet.opus_5_6_models, []);
  assert.deepEqual(onlySonnet.sonnet_5_6_models, ['claude-sonnet-5-6']);
  assert.equal(onlySonnet.recommended_model, 'claude-sonnet-5-6');
  assert.equal(onlySonnet.default_model, 'claude-opus-5-6');

  const both = classifyClaudeModels(['claude-sonnet-5-6', 'claude-opus-5-6']);
  assert.equal(both.opus_5_6_detected, true);
  assert.equal(both.sonnet_5_6_detected, true);
  assert.deepEqual(both.opus_5_6_models, ['claude-opus-5-6']);
  assert.deepEqual(both.sonnet_5_6_models, ['claude-sonnet-5-6']);
  assert.equal(both.recommended_model, 'claude-opus-5-6');

  const neither = classifyClaudeModels(['claude-opus-5-5', 'claude-sonnet-5-5']);
  assert.equal(neither.opus_5_6_detected, false);
  assert.equal(neither.sonnet_5_6_detected, false);
  assert.deepEqual(neither.opus_5_6_models, []);
  assert.deepEqual(neither.sonnet_5_6_models, []);
  assert.equal(neither.recommended_model, null);
  assert.equal(neither.default_model, 'claude-opus-5-6');

  const empty = classifyClaudeModels([]);
  assert.equal(empty.opus_5_6_detected, false);
  assert.equal(empty.sonnet_5_6_detected, false);
  assert.equal(empty.recommended_model, null);
});

test('README passes strict blocklist and LIVE link checks', async () => {
  const readme = await readFile(new URL('../README.md', import.meta.url), 'utf8');
  const low = readme.toLowerCase();
  for (const banned of ['fal.ai', 'kie.ai', 'openrouter', 'cometapi', 'evolink', 'reddit.com', 'redd.it']) {
    assert.equal(low.includes(banned), false, `Found banned term: ${banned}`);
  }
  assert.ok(readme.includes('https://beatapi.io/claude-opus-5-6-api'));
  assert.ok(readme.includes('https://beatapi.io/claude-sonnet-5-6-api'));
  assert.ok(readme.includes('https://beatapi.io/docs/api-reference/text-api/claude-messages'));
  assert.ok(readme.includes('claude-opus-5-6'));
  assert.ok(readme.includes('claude-sonnet-5-6'));
});
