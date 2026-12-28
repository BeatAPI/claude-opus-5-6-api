# [INPUT]: 同包客户端实现
# [OUTPUT]: SDK 公共接口和发行版本
# [POS]: Python 包入口
# [PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
"""Claude Opus 5.6 & Sonnet 5.6 API starter & Messages client via BeatAPI."""
from .client import (
    DEFAULT_BASE_URL,
    DEFAULT_MODEL,
    FALLBACK_BASE_URL,
    MODEL_RATES,
    OPUS_5_6_MODEL,
    RATES,
    SONNET_5_6_MODEL,
    build_messages_payload,
    classify_claude_models,
    estimate_cost,
    probe_models,
    send_message,
)

__all__ = [
    "DEFAULT_BASE_URL",
    "DEFAULT_MODEL",
    "FALLBACK_BASE_URL",
    "MODEL_RATES",
    "OPUS_5_6_MODEL",
    "RATES",
    "SONNET_5_6_MODEL",
    "build_messages_payload",
    "classify_claude_models",
    "estimate_cost",
    "probe_models",
    "send_message",
]
__version__ = "0.2.1"
