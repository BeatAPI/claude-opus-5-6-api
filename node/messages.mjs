#!/usr/bin/env node
const baseUrl = (process.env.BEATAPI_BASE_URL || 'https://direct.beatapi.io').replace(/\/$/, '');
const model = process.env.CLAUDE_MODEL || 'claude-opus-5-6';
const apiKey = (process.env.BEATAPI_API_KEY || '').trim();
if (!apiKey) {
  console.error('Set BEATAPI_API_KEY before sending Messages requests.');
  process.exit(1);
}

const prompt = process.argv.slice(2).join(' ') || 'Explain how window.seek(t) prevents frame drift when rendering HTML animations to MP4.';
const systemText = 'You are an expert Claude Code and pure-code video rendering engineer. Keep answers minimal and reproducible.';

const res = await fetch(`${baseUrl}/v1/messages`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'anthropic-version': '2023-06-01',
    'x-api-key': apiKey,
    Authorization: `Bearer ${apiKey}`,
  },
  body: JSON.stringify({
    model,
    max_tokens: 1024,
    system: [{ type: 'text', text: systemText, cache_control: { type: 'ephemeral' } }],
    messages: [{ role: 'user', content: prompt }],
  }),
  signal: AbortSignal.timeout(120000),
});

if (!res.ok) {
  console.error(`BeatAPI HTTP ${res.status}: ${await res.text()}`);
  process.exit(1);
}
console.log(JSON.stringify(await res.json(), null, 2));
