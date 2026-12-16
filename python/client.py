#!/usr/bin/env python3
"""Zero-dependency BeatAPI Messages API client with Prompt Caching and Day-1 model swap."""
import json
import os
import sys
import urllib.request

BASE_URL = os.environ.get("BEATAPI_BASE_URL", "https://api.beatapi.io").rstrip("/")
MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")

# Verified live rates on 2026-12-16 (USD per 1M tokens) for claude-opus-5-5
RATES = {
    "beatapi": {"input": 1.40, "cached_read": 0.07, "output": 7.00},
    "anthropic_official": {"input": 4.00, "cached_read": 0.40, "output": 20.00},
}


def estimate_cost(input_tokens: int, cached_read_tokens: int, output_tokens: int) -> dict:
    def calc(r):
        return round(
            (input_tokens * r["input"] + cached_read_tokens * r["cached_read"] + output_tokens * r["output"]) / 1_000_000,
            6,
        )
    beatapi_usd = calc(RATES["beatapi"])
    official_usd = calc(RATES["anthropic_official"])
    savings_pct = round((1 - beatapi_usd / official_usd) * 100, 2) if official_usd else 0.0
    return {
        "model": MODEL,
        "as_of": "2026-12-16",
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
