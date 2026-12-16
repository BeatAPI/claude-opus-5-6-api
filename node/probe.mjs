#!/usr/bin/env node
const baseUrl = (process.env.BEATAPI_BASE_URL || 'https://api.beatapi.io').replace(/\/$/, '');
const apiKey = (process.env.BEATAPI_API_KEY || '').trim();
const headers = { Accept: 'application/json' };
if (apiKey) headers.Authorization = `Bearer ${apiKey}`;

const res = await fetch(`${baseUrl}/v1/models`, { headers, signal: AbortSignal.timeout(30000) });
if (!res.ok) throw new Error(`BeatAPI /v1/models returned HTTP ${res.status}`);
const payload = await res.json();
const ids = (payload.data || []).map((m) => m.id).filter(Boolean).sort();
const claudeIds = ids.filter((id) => /claude|opus/i.test(id));
const opus56 = claudeIds.filter((id) => /5[-.]6/.test(id));

console.log(JSON.stringify({
  endpoint: `${baseUrl}/v1/models`,
  opus_5_6_detected: opus56.length > 0,
  opus_5_6_models: opus56,
  recommended_live_model: opus56[0] || 'claude-opus-5-5',
  live_claude_models: claudeIds,
}, null, 2));
