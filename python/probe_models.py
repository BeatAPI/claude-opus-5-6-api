#!/usr/bin/env python3
"""Zero-cost live model check for Claude Opus 5.6 & Sonnet 5.6 on BeatAPI (/v1/models)."""
from __future__ import annotations

import json
import os
import sys
import urllib.request

BASE_URL = os.environ.get("BEATAPI_BASE_URL", "https://direct.beatapi.io").rstrip("/")
API_KEY = os.environ.get("BEATAPI_API_KEY", "").strip()
OPUS_5_6_MODEL = "claude-opus-5-6"
SONNET_5_6_MODEL = "claude-sonnet-5-6"
DEFAULT_MODEL = os.environ.get("CLAUDE_MODEL", OPUS_5_6_MODEL).strip() or OPUS_5_6_MODEL


def classify_claude_models(ids: list[str], default_model: str = DEFAULT_MODEL) -> dict:
    clean_ids = sorted(m for m in ids if isinstance(m, str) and m)
    claude_ids = [m for m in clean_ids if any(tok in m.lower() for tok in ("claude", "opus", "sonnet"))]
    opus_5_6_ids = [m for m in clean_ids if m == OPUS_5_6_MODEL]
    sonnet_5_6_ids = [m for m in clean_ids if m == SONNET_5_6_MODEL]
    opus_detected = len(opus_5_6_ids) > 0
    sonnet_detected = len(sonnet_5_6_ids) > 0
    if opus_detected:
        recommended: str | None = OPUS_5_6_MODEL
    elif sonnet_detected:
        recommended = SONNET_5_6_MODEL
    else:
        recommended = None
    return {
        "opus_5_6_detected": opus_detected,
        "sonnet_5_6_detected": sonnet_detected,
        "opus_5_6_models": opus_5_6_ids,
        "sonnet_5_6_models": sonnet_5_6_ids,
        "recommended_model": recommended,
        "default_model": default_model,
        "live_claude_models": claude_ids,
    }


def probe_models() -> dict:
    headers = {"Accept": "application/json"}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    req = urllib.request.Request(f"{BASE_URL}/v1/models", headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    ids = [m.get("id", "") for m in payload.get("data", []) if isinstance(m, dict)]
    return {
        "endpoint": f"{BASE_URL}/v1/models",
        **classify_claude_models(ids),
    }


if __name__ == "__main__":
    try:
        result = probe_models()
        print(json.dumps(result, indent=2))
        sys.exit(0)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, indent=2), file=sys.stderr)
        sys.exit(1)
