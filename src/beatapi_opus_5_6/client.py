"""Zero-dependency BeatAPI client for LIVE Claude Opus 5.6 & Sonnet 5.6 Messages API."""
from __future__ import annotations

import json
import os
import urllib.request
from typing import Any

DEFAULT_BASE_URL = "https://direct.beatapi.io"
FALLBACK_BASE_URL = "https://api.beatapi.io"
OPUS_5_6_MODEL = "claude-opus-5-6"
SONNET_5_6_MODEL = "claude-sonnet-5-6"
DEFAULT_MODEL = OPUS_5_6_MODEL

# Verified LIVE BeatAPI pricing on 2026-12-22 (USD per 1M tokens · 65% off Anthropic official)
MODEL_RATES: dict[str, dict[str, dict[str, float]]] = {
    "claude-opus-5-6": {
        "beatapi": {
            "input": 1.40,
            "cached_read": 0.07,
            "cache_write_5m": 1.75,
            "cache_write_1h": 2.80,
            "output": 7.00,
        },
        "anthropic_official": {
            "input": 4.00,
            "cached_read": 0.40,
            "cache_write_5m": 5.00,
            "cache_write_1h": 8.00,
            "output": 20.00,
        },
    },
    "claude-sonnet-5-6": {
        "beatapi": {
            "input": 0.70,
            "cached_read": 0.07,
            "cache_write_5m": 0.875,
            "cache_write_1h": 1.40,
            "output": 3.50,
        },
        "anthropic_official": {
            "input": 2.00,
            "cached_read": 0.20,
            "cache_write_5m": 2.50,
            "cache_write_1h": 4.00,
            "output": 10.00,
        },
    },
}
# Parallel legacy compatibility at identical rates
MODEL_RATES["claude-opus-5-5"] = MODEL_RATES["claude-opus-5-6"]
MODEL_RATES["claude-sonnet-5-5"] = MODEL_RATES["claude-sonnet-5-6"]

# Default Opus rate alias for backwards compatibility
RATES: dict[str, dict[str, float]] = MODEL_RATES["claude-opus-5-6"]


def get_base_url(base_url: str | None = None) -> str:
    return (base_url or os.environ.get("BEATAPI_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")


def get_model(model: str | None = None) -> str:
    return (model or os.environ.get("CLAUDE_MODEL") or DEFAULT_MODEL).strip()


def _resolve_rates(model_id: str) -> dict[str, dict[str, float]]:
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
) -> dict[str, Any]:
    resolved_model = get_model(model)
    rates = _resolve_rates(resolved_model)

    def calc(r: dict[str, float]) -> float:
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
        "model": resolved_model,
        "as_of": "2026-12-22",
        "beatapi_usd": beatapi_usd,
        "anthropic_official_usd": official_usd,
        "savings_pct": savings_pct,
    }


def classify_claude_models(
    ids: list[str],
    default_model: str | None = None,
) -> dict[str, Any]:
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
        "default_model": get_model(default_model),
        "live_claude_models": claude_ids,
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
    ids = [m.get("id", "") for m in payload.get("data", []) if isinstance(m, dict)]
    return {
        "endpoint": endpoint,
        **classify_claude_models(ids),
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
