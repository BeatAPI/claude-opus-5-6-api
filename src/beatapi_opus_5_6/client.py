"""Zero-dependency BeatAPI client for Claude Opus 5.6 Day-1 probe and live claude-opus-5-5 Messages API."""
from __future__ import annotations

import json
import os
import urllib.request
from typing import Any

DEFAULT_BASE_URL = "https://api.beatapi.io"
DEFAULT_MODEL = "claude-opus-5-5"

# Verified live rates on 2026-12-16 (USD per 1M tokens) for claude-opus-5-5
RATES: dict[str, dict[str, float]] = {
    "beatapi": {"input": 1.40, "cached_read": 0.07, "output": 7.00},
    "anthropic_official": {"input": 4.00, "cached_read": 0.40, "output": 20.00},
}


def get_base_url(base_url: str | None = None) -> str:
    return (base_url or os.environ.get("BEATAPI_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")


def get_model(model: str | None = None) -> str:
    return (model or os.environ.get("CLAUDE_MODEL") or DEFAULT_MODEL).strip()


def estimate_cost(
    input_tokens: int,
    cached_read_tokens: int,
    output_tokens: int,
    model: str | None = None,
) -> dict[str, Any]:
    def calc(r: dict[str, float]) -> float:
        return round(
            (input_tokens * r["input"] + cached_read_tokens * r["cached_read"] + output_tokens * r["output"])
            / 1_000_000,
            6,
        )

    beatapi_usd = calc(RATES["beatapi"])
    official_usd = calc(RATES["anthropic_official"])
    savings_pct = round((1 - beatapi_usd / official_usd) * 100, 2) if official_usd else 0.0
    return {
        "model": get_model(model),
        "as_of": "2026-12-16",
        "beatapi_usd": beatapi_usd,
        "anthropic_official_usd": official_usd,
        "savings_pct": savings_pct,
    }


def probe_models(
    base_url: str | None = None,
    api_key: str | None = None,
    timeout: int = 30,
) -> dict[str, Any]:
    endpoint = f"{get_base_url(base_url)}/v1/models"
    key = (api_key if api_key is not None else os.environ.get("BEATAPI_API_KEY", "")).strip()
    headers = {"Accept": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(endpoint, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    ids = sorted(m.get("id", "") for m in payload.get("data", []) if isinstance(m, dict))
    claude_ids = [m for m in ids if "claude" in m.lower() or "opus" in m.lower()]
    opus_5_6_ids = [m for m in claude_ids if "5-6" in m or "5.6" in m]
    return {
        "endpoint": endpoint,
        "opus_5_6_detected": len(opus_5_6_ids) > 0,
        "opus_5_6_models": opus_5_6_ids,
        "recommended_live_model": opus_5_6_ids[0] if opus_5_6_ids else DEFAULT_MODEL,
        "live_claude_models": claude_ids,
    }


def build_messages_payload(
    prompt: str,
    system_context: str = "",
    enable_cache: bool = True,
    max_tokens: int = 1024,
    model: str | None = None,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "model": get_model(model),
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system_context:
        block: dict[str, Any] = {"type": "text", "text": system_context}
        if enable_cache:
            block["cache_control"] = {"type": "ephemeral"}
        body["system"] = [block]
    return body


def send_message(
    prompt: str,
    system_context: str = "",
    enable_cache: bool = True,
    max_tokens: int = 1024,
    model: str | None = None,
    base_url: str | None = None,
    api_key: str | None = None,
    timeout: int = 120,
) -> dict[str, Any]:
    key = (api_key if api_key is not None else os.environ.get("BEATAPI_API_KEY", "")).strip()
    if not key:
        raise RuntimeError("Set BEATAPI_API_KEY before sending paid Messages API requests.")

    body = build_messages_payload(
        prompt=prompt,
        system_context=system_context,
        enable_cache=enable_cache,
        max_tokens=max_tokens,
        model=model,
    )
    req = urllib.request.Request(
        f"{get_base_url(base_url)}/v1/messages",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "x-api-key": key,
            "Authorization": f"Bearer {key}",
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))
