#!/usr/bin/env python3
"""Zero-dependency BeatAPI Messages API client for LIVE claude-opus-5-6 & claude-sonnet-5-6."""
from __future__ import annotations

import json
import os
import sys
import urllib.request

BASE_URL = os.environ.get("BEATAPI_BASE_URL", "https://direct.beatapi.io").rstrip("/")
MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-6")

# Verified LIVE BeatAPI rates on 2026-12-22 (USD per 1M tokens · 65% off Anthropic official)
MODEL_RATES = {
    "claude-opus-5-6": {
        "beatapi": {"input": 1.40, "cached_read": 0.07, "cache_write_5m": 1.75, "cache_write_1h": 2.80, "output": 7.00},
        "anthropic_official": {"input": 4.00, "cached_read": 0.40, "cache_write_5m": 5.00, "cache_write_1h": 8.00, "output": 20.00},
    },
    "claude-sonnet-5-6": {
        "beatapi": {"input": 0.70, "cached_read": 0.07, "cache_write_5m": 0.875, "cache_write_1h": 1.40, "output": 3.50},
        "anthropic_official": {"input": 2.00, "cached_read": 0.20, "cache_write_5m": 2.50, "cache_write_1h": 4.00, "output": 10.00},
    },
}
MODEL_RATES["claude-opus-5-5"] = MODEL_RATES["claude-opus-5-6"]
MODEL_RATES["claude-sonnet-5-5"] = MODEL_RATES["claude-sonnet-5-6"]
RATES = MODEL_RATES["claude-opus-5-6"]


def _resolve_rates(model_id: str) -> dict:
    low = model_id.lower()
    if low in MODEL_RATES:
        return MODEL_RATES[low]
    if "sonnet" in low:
        return MODEL_RATES["claude-sonnet-5-6"]
    return MODEL_RATES["claude-opus-5-6"]


def estimate_cost(
    input_tokens: int,
    cached_read_tokens: int,
    output_tokens: int,
    model: str | None = None,
    cache_write_5m_tokens: int = 0,
    cache_write_1h_tokens: int = 0,
) -> dict:
    chosen = (model or MODEL).strip()
    rates = _resolve_rates(chosen)

    def calc(r):
        return round(
            (
                input_tokens * r["input"]
                + cached_read_tokens * r["cached_read"]
                + cache_write_5m_tokens * r["cache_write_5m"]
                + cache_write_1h_tokens * r["cache_write_1h"]
                + output_tokens * r["output"]
            )
            / 1_000_000,
            6,
        )

    beatapi_usd = calc(rates["beatapi"])
    official_usd = calc(rates["anthropic_official"])
    savings_pct = round((1 - beatapi_usd / official_usd) * 100, 2) if official_usd else 0.0
    return {
        "model": chosen,
        "as_of": "2026-12-22",
        "beatapi_usd": beatapi_usd,
        "anthropic_official_usd": official_usd,
        "savings_pct": savings_pct,
    }


def send_message(prompt: str, system_context: str = "", enable_cache: bool = True, max_tokens: int = 1024) -> dict:
    api_key = os.environ.get("BEATAPI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Set BEATAPI_API_KEY before sending paid Messages API requests.")

    body: dict = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system_context:
        block = {"type": "text", "text": system_context}
        if enable_cache:
            block["cache_control"] = {"type": "ephemeral"}
        body["system"] = [block]

    req = urllib.request.Request(
        f"{BASE_URL}/v1/messages",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "x-api-key": api_key,
            "Authorization": f"Bearer {api_key}",
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "cost":
        inp = int(sys.argv[2]) if len(sys.argv) > 2 else 120_000
        cached = int(sys.argv[3]) if len(sys.argv) > 3 else 800_000
        out = int(sys.argv[4]) if len(sys.argv) > 4 else 48_000
        print(json.dumps(estimate_cost(inp, cached, out), indent=2))
    else:
        user_prompt = " ".join(sys.argv[1:]) or "Write a minimal HTML canvas animation with a deterministic window.seek(t) hook."
        system_brief = (
            "You are a deterministic creative-coding engineer. Always expose window.seek(t) "
            "where t is in seconds so headless Chromium can render 60fps MP4 frames with zero drift."
        )
        print(json.dumps(send_message(user_prompt, system_brief, enable_cache=True), indent=2))
