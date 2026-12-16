"""Claude Opus 5.6 API starter & Day-1 probe via BeatAPI."""
from .client import RATES, build_messages_payload, estimate_cost, probe_models, send_message

__all__ = [
    "RATES",
    "build_messages_payload",
    "estimate_cost",
    "probe_models",
    "send_message",
]
__version__ = "0.1.0"
