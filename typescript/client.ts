export interface OpusUsage {
  inputTokens: number;
  cachedReadTokens?: number;
  cacheWrite5mTokens?: number;
  cacheWrite1hTokens?: number;
  outputTokens: number;
}

export interface CostEstimate {
  model: string;
  asOf: string;
  beatapiUsd: number;
  anthropicOfficialUsd: number;
  savingsPct: number;
}

export interface MessagesRequestOptions {
  apiKey: string;
  prompt: string;
  systemContext?: string;
  enablePromptCache?: boolean;
  model?: string;
  maxTokens?: number;
  baseUrl?: string;
}

export const DEFAULT_BASE_URL = 'https://direct.beatapi.io';
export const FALLBACK_BASE_URL = 'https://api.beatapi.io';
export const DEFAULT_MODEL = 'claude-opus-5-6';

export const LIVE_RATE_CARD_2026_12_22 = {
  defaultModel: 'claude-opus-5-6',
  contextWindow: 1_000_000,
  models: {
    'claude-opus-5-6': {
      beatapiPerMillionUsd: { input: 1.4, cachedRead: 0.07, cacheWrite5m: 1.75, cacheWrite1h: 2.8, output: 7.0 },
      anthropicOfficialPerMillionUsd: { input: 4.0, cachedRead: 0.4, cacheWrite5m: 5.0, cacheWrite1h: 8.0, output: 20.0 },
    },
    'claude-sonnet-5-6': {
      beatapiPerMillionUsd: { input: 0.7, cachedRead: 0.07, cacheWrite5m: 0.875, cacheWrite1h: 1.4, output: 3.5 },
      anthropicOfficialPerMillionUsd: { input: 2.0, cachedRead: 0.2, cacheWrite5m: 2.5, cacheWrite1h: 4.0, output: 10.0 },
    },
  },
} as const;

export function estimateOpusCost(
  usage: OpusUsage,
  model = process.env.CLAUDE_MODEL || DEFAULT_MODEL,
): CostEstimate {
  const cached = usage.cachedReadTokens ?? 0;
  const write5m = usage.cacheWrite5mTokens ?? 0;
  const write1h = usage.cacheWrite1hTokens ?? 0;
  const isSonnet = model.toLowerCase().includes('sonnet');
  const rateEntry = isSonnet
    ? LIVE_RATE_CARD_2026_12_22.models['claude-sonnet-5-6']
    : LIVE_RATE_CARD_2026_12_22.models['claude-opus-5-6'];
  const b = rateEntry.beatapiPerMillionUsd;
  const o = rateEntry.anthropicOfficialPerMillionUsd;
  const beatapiUsd = Number(
    (
      (usage.inputTokens * b.input +
        cached * b.cachedRead +
        write5m * b.cacheWrite5m +
        write1h * b.cacheWrite1h +
        usage.outputTokens * b.output) /
      1_000_000
    ).toFixed(6),
  );
  const anthropicOfficialUsd = Number(
    (
      (usage.inputTokens * o.input +
        cached * o.cachedRead +
        write5m * o.cacheWrite5m +
        write1h * o.cacheWrite1h +
        usage.outputTokens * o.output) /
      1_000_000
    ).toFixed(6),
  );
  const savingsPct = anthropicOfficialUsd > 0
    ? Number(((1 - beatapiUsd / anthropicOfficialUsd) * 100).toFixed(2))
    : 0;
  return { model, asOf: '2026-12-22', beatapiUsd, anthropicOfficialUsd, savingsPct };
}

export async function createClaudeMessage(opts: MessagesRequestOptions): Promise<Record<string, unknown>> {
  const baseUrl = (opts.baseUrl || process.env.BEATAPI_BASE_URL || DEFAULT_BASE_URL).replace(/\/$/, '');
  const model = opts.model || process.env.CLAUDE_MODEL || DEFAULT_MODEL;
  const body: Record<string, unknown> = {
    model,
    max_tokens: opts.maxTokens ?? 1024,
    messages: [{ role: 'user', content: opts.prompt }],
  };
  if (opts.systemContext) {
    const block: Record<string, unknown> = { type: 'text', text: opts.systemContext };
    if (opts.enablePromptCache ?? true) block.cache_control = { type: 'ephemeral' };
    body.system = [block];
  }
  const res = await fetch(`${baseUrl}/v1/messages`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'anthropic-version': '2023-06-01',
      'x-api-key': opts.apiKey,
      Authorization: `Bearer ${opts.apiKey}`,
    },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(120000),
  });
  if (!res.ok) throw new Error(`BeatAPI HTTP ${res.status}`);
  return (await res.json()) as Record<string, unknown>;
}
