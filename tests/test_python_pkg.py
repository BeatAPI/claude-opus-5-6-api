import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from beatapi_opus_5_6 import (
    DEFAULT_BASE_URL,
    DEFAULT_MODEL,
    __version__,
    build_messages_payload,
    estimate_cost,
    probe_models,
    send_message,
)


class TestBeatApiOpus56Package(unittest.TestCase):
    def test_defaults_are_live(self):
        self.assertEqual(__version__, "0.2.0")
        self.assertEqual(DEFAULT_MODEL, "claude-opus-5-6")
        self.assertEqual(DEFAULT_BASE_URL, "https://direct.beatapi.io")

    def test_estimate_cost_opus_and_sonnet_5_6(self):
        opus = estimate_cost(120_000, 800_000, 48_000, model="claude-opus-5-6")
        self.assertEqual(opus["model"], "claude-opus-5-6")
        self.assertEqual(opus["beatapi_usd"], 0.56)
        self.assertEqual(opus["anthropic_official_usd"], 1.76)
        self.assertEqual(opus["savings_pct"], 68.18)

        sonnet = estimate_cost(120_000, 800_000, 48_000, model="claude-sonnet-5-6")
        self.assertEqual(sonnet["model"], "claude-sonnet-5-6")
        self.assertEqual(sonnet["beatapi_usd"], 0.308)
        self.assertEqual(sonnet["anthropic_official_usd"], 0.88)
        self.assertEqual(sonnet["savings_pct"], 65.0)

        with_writes = estimate_cost(
            0, 0, 0, model="claude-opus-5-6", cache_write_5m_tokens=1_000_000, cache_write_1h_tokens=1_000_000
        )
        self.assertEqual(with_writes["beatapi_usd"], 4.55)
        self.assertEqual(with_writes["anthropic_official_usd"], 13.0)

    def test_build_messages_payload_defaults_to_opus_5_6_and_supports_legacy(self):
        body = build_messages_payload(
            prompt="Hello",
            system_context="Cached system prompt",
            enable_cache=True,
            max_tokens=512,
        )
        self.assertEqual(body["model"], "claude-opus-5-6")
        self.assertEqual(body["max_tokens"], 512)
        self.assertEqual(body["system"][0]["cache_control"], {"type": "ephemeral"})

        legacy = build_messages_payload(prompt="Hi", model="claude-opus-5-5")
        self.assertEqual(legacy["model"], "claude-opus-5-5")

    def test_send_message_requires_key(self):
        with mock.patch.dict("os.environ", {"BEATAPI_API_KEY": ""}, clear=False):
            with self.assertRaises(RuntimeError):
                send_message("Hi", api_key="")

    def test_probe_models_detects_live_5_6(self):
        sample = json.dumps(
            {"data": [{"id": "claude-opus-5-6"}, {"id": "claude-sonnet-5-6"}, {"id": "claude-opus-5-5"}]}
        ).encode("utf-8")
        fake_resp = mock.MagicMock()
        fake_resp.__enter__.return_value.read.return_value = sample
        with mock.patch("urllib.request.urlopen", return_value=fake_resp):
            out = probe_models(api_key="")
        self.assertTrue(out["opus_5_6_detected"])
        self.assertEqual(out["recommended_live_model"], "claude-opus-5-6")
        self.assertIn("claude-sonnet-5-6", out["opus_5_6_models"])


if __name__ == "__main__":
    unittest.main()
