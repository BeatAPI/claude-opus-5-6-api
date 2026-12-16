---
name: claude-opus-5-6-api
description: Claude Opus 5.6 API starter skill via BeatAPI — probe live GET /v1/models for Opus 5.6 Day-1 availability, call Anthropic Messages API with $0.07/1M Prompt Caching on live claude-opus-5-5 (65% off), and switch CLAUDE_MODEL in one env var.
---

# Claude Opus 5.6 API Skill (BeatAPI)

Use this skill when a developer asks to test, integrate, or prepare for **Claude Opus 5.6 API** via BeatAPI (`https://api.beatapi.io`) while running production traffic on live `claude-opus-5-5` (65% off standard pricing) with Day-1 zero-code swap.

## Truthfulness Boundary
- Default live model: `claude-opus-5-5` (`$1.40` input / `$0.07` cached read / `$7.00` output per 1M tokens on BeatAPI).
- Never fabricate a `claude-opus-5-6` model ID or price before `GET https://api.beatapi.io/v1/models` returns it.
- Homepage & API keys: https://beatapi.io/claude-opus-5-5-api

## Zero-Cost Day-1 Launch Probe
Run before any paid call to check whether Claude Opus 5.6 is live on BeatAPI:

```bash
python3 python/probe_models.py
# or via the Python package CLI:
beatapi-opus-5-6 probe
```

## Anthropic Messages API with Prompt Caching (`$0.07/1M` cached read)
Set `BEATAPI_API_KEY` (and keep `CLAUDE_MODEL=claude-opus-5-5` until Day-1 Opus 5.6 ID appears):

```python
from beatapi_opus_5_6 import send_message, estimate_cost

print(estimate_cost(input_tokens=120_000, cached_read_tokens=800_000, output_tokens=48_000))
resp = send_message(
    prompt="Build a deterministic HTML canvas animation with window.seek(t).",
    system_context="Always expose window.seek(t) in seconds for 60fps capture.",
    enable_cache=True,
)
```

## Client Config Templates
- Claude Code: `configs/claude-code.sh`
- Cursor: `configs/cursor.txt`
- Windsurf: `configs/windsurf.txt`
