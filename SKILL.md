---
name: claude-opus-5-6-api
description: LIVE Claude Opus 5.6 & Sonnet 5.6 API starter skill via BeatAPI — call Anthropic Messages API (https://direct.beatapi.io) with claude-opus-5-6 ($1.40/$7.00, $0.07 cached, 65% off) or claude-sonnet-5-6 ($0.70/$3.50, 65% off) and run zero-cost /v1/models checks.
---

# Claude Opus 5.6 & Sonnet 5.6 API Skill (BeatAPI)

Use this skill when a developer integrates **Claude Opus 5.6** (`claude-opus-5-6`) or **Claude Sonnet 5.6** (`claude-sonnet-5-6`) via BeatAPI (`https://direct.beatapi.io`, fallback `https://api.beatapi.io`) at **65% off** Anthropic official pricing.

## Live Facts & Pricing (2026-12-22)
- **`claude-opus-5-6`** (default, 1M context): `$1.40` Input / `$0.07` Cached / `$1.75` Cache Write 5m / `$2.80` Cache Write 1h / `$7.00` Output per 1M tokens (65% off `$4.00/$20.00`).
- **`claude-sonnet-5-6`**: `$0.70` Input / `$0.07` Cached / `$0.875` Cache Write 5m / `$1.40` Cache Write 1h / `$3.50` Output per 1M tokens (65% off `$2.00/$10.00`).
- Parallel compatibility: `claude-opus-5-5` and `claude-sonnet-5-5` remain live at identical rates.
- API Page & Keys: https://beatapi.io/claude-opus-5-6-api
- Claude Messages Docs: https://docs.beatapi.io/api-reference/text-api/claude-messages

## Zero-Cost Live Model Verification
Check active Claude 5.6 model IDs on BeatAPI with zero token spend:

```bash
python3 python/probe_models.py
# or via the Python package CLI:
beatapi-opus-5-6 probe
```

## Anthropic Messages API with Prompt Caching (`$0.07/1M` cached read)
Set `BEATAPI_API_KEY` (`CLAUDE_MODEL` defaults to `claude-opus-5-6`; set `claude-sonnet-5-6` for fast/cost-optimized workloads):

```python
from beatapi_opus_5_6 import send_message, estimate_cost

print(estimate_cost(input_tokens=120_000, cached_read_tokens=800_000, output_tokens=48_000))
resp = send_message(
    prompt="Build a deterministic HTML canvas animation with window.seek(t).",
    system_context="Always expose window.seek(t) in seconds for 60fps capture.",
    enable_cache=True,
    model="claude-opus-5-6",
)
```

## Client Config Templates
- Claude Code: `configs/claude-code.sh`
- Cursor: `configs/cursor.txt`
- Windsurf: `configs/windsurf.txt`
