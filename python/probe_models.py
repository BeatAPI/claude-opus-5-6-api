#!/usr/bin/env python3
"""Zero-cost live model check for Claude Opus 5.6 & Sonnet 5.6 on BeatAPI (/v1/models)."""
import json
import os
import sys
import urllib.request

BASE_URL = os.environ.get("BEATAPI_BASE_URL", "https://direct.beatapi.io").rstrip("/")
API_KEY = os.environ.get("BEATAPI_API_KEY", "").strip()


def probe_models() -> dict:
    headers = {"Accept": "application/json"}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    req = urllib.request.Request(f"{BASE_URL}/v1/models", headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    ids = sorted(m.get("id", "") for m in payload.get("data", []) if isinstance(m, dict))
    claude_ids = [m for m in ids if "claude" in m.lower() or "opus" in m.lower()]
    opus_5_6_ids = [m for m in claude_ids if "5-6" in m or "5.6" in m]
    recommended = "claude-opus-5-6" if "claude-opus-5-6" in opus_5_6_ids else (opus_5_6_ids[0] if opus_5_6_ids else "claude-opus-5-6")
    return {
        "endpoint": f"{BASE_URL}/v1/models",
        "opus_5_6_detected": len(opus_5_6_ids) > 0,
        "opus_5_6_models": opus_5_6_ids,
        "recommended_live_model": recommended,
        "live_claude_models": claude_ids,
    }


if __name__ == "__main__":
    try:
        result = probe_models()
        print(json.dumps(result, indent=2))
        sys.exit(0)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, indent=2), file=sys.stderr)
        sys.exit(1)
