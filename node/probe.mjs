#!/usr/bin/env node
import { pathToFileURL } from 'node:url';

export const OPUS_5_6_MODEL = 'claude-opus-5-6';
export const SONNET_5_6_MODEL = 'claude-sonnet-5-6';

export function classifyClaudeModels(ids, defaultModel = process.env.CLAUDE_MODEL || OPUS_5_6_MODEL) {
  const cleanIds = (ids || []).filter((id) => typeof id === 'string' && id.length > 0).sort();
  const claudeIds = cleanIds.filter((id) => /claude|opus|sonnet/i.test(id));
  const opus56 = cleanIds.filter((id) => id === OPUS_5_6_MODEL);
  const sonnet56 = cleanIds.filter((id) => id === SONNET_5_6_MODEL);
  const opusDetected = opus56.length > 0;
  const sonnetDetected = sonnet56.length > 0;
  const recommended = opusDetected ? OPUS_5_6_MODEL : (sonnetDetected ? SONNET_5_6_MODEL : null);
  return {
    opus_5_6_detected: opusDetected,
    sonnet_5_6_detected: sonnetDetected,
    opus_5_6_models: opus56,
    sonnet_5_6_models: sonnet56,
    recommended_model: recommended,
    default_model: defaultModel,
    live_claude_models: claudeIds,
  };
}

export async function probeModels({
  baseUrl = process.env.BEATAPI_BASE_URL || 'https://direct.beatapi.io',
  apiKey = process.env.BEATAPI_API_KEY || '',
} = {}) {
  const cleanBase = baseUrl.replace(/\/$/, '');
  const headers = { Accept: 'application/json' };
  if (apiKey.trim()) headers.Authorization = `Bearer ${apiKey.trim()}`;

  const res = await fetch(`${cleanBase}/v1/models`, { headers, signal: AbortSignal.timeout(30000) });
  if (!res.ok) throw new Error(`BeatAPI /v1/models returned HTTP ${res.status}`);
  const payload = await res.json();
  const ids = (payload.data || []).map((m) => m?.id).filter(Boolean);
  return {
    endpoint: `${cleanBase}/v1/models`,
    ...classifyClaudeModels(ids),
  };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const result = await probeModels();
  console.log(JSON.stringify(result, null, 2));
}
