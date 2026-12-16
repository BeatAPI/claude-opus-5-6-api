export interface OpusUsage {
  inputTokens: number;
  cachedReadTokens?: number;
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

export const LIVE_RATE_CARD_2026_12_16 = {
  model: 'claude-opus-5-5',
  contextWindow: 1_000_000,
  maxOutputTokens: 128_000,
  beatapiPerMillionUsd: { input: 1.4, cachedRead: 0.07, output: 7.0 },
  anthropicOfficialPerMillionUsd: { input: 4.0, cachedRead: 0.4, output: 20.0 },
} as const;

export function estimateOpusCost(
  usage: OpusUsage,
  model = process.env.CLAUDE_MODEL || 'claude-opus-5-5',
): CostEstimate {
  const cached = usage.cachedReadTokens ?? 0;
  const b = LIVE_RATE_CARD_2026_12_16.beatapiPerMillionUsd;
  const o = LIVE_RATE_CARD_2026_12_16.anthropicOfficialPerMillionUsd;
  const beatapiUsd = Number(
    ((usage.inputTokens * b.input + cached * b.cachedRead + usage.outputTokens * b.output) / 1_000_000).toFixed(6),
  );
  const anthropicOfficialUsd = Number(
    ((usage.inputTokens * o.input + cached * o.cachedRead + usage.outputTokens * o.output) / 1_000_000).toFixed(6),
  );
  const savingsPct = anthropicOfficialUsd > 0
    ? Number(((1 - beatapiUsd / anthropicOfficialUsd) * 100).toFixed(2))
    : 0;
  return { model, asOf: '2026-12-16', beatapiUsd, anthropicOfficialUsd, savingsPct };
}

export async function createClaudeMessage(opts: MessagesRequestOptions): Promise<Record<string, unknown>> {
  const baseUrl = (opts.baseUrl || process.env.BEATAPI_BASE_URL || 'https://api.beatapi.io').replace(/\/$/, '');
  const model = opts.model || process.env.CLAUDE_MODEL || 'claude-opus-5-5';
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
