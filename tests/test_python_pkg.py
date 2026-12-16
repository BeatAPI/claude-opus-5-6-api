import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from beatapi_opus_5_6 import build_messages_payload, estimate_cost, probe_models, send_message


class TestBeatApiOpus56Package(unittest.TestCase):
    def test_estimate_cost_matches_verified_rates(self):
        res = estimate_cost(120_000, 800_000, 48_000)
        self.assertEqual(res["beatapi_usd"], 0.56)
        self.assertEqual(res["anthropic_official_usd"], 1.76)
        self.assertEqual(res["savings_pct"], 68.18)

    def test_build_messages_payload_with_prompt_caching(self):
        body = build_messages_payload(
            prompt="Hello",
            system_context="Cached system prompt",
            enable_cache=True,
            max_tokens=512,
            model="claude-opus-5-5",
        )
        self.assertEqual(body["model"], "claude-opus-5-5")
        self.assertEqual(body["max_tokens"], 512)
        self.assertEqual(body["system"][0]["cache_control"], {"type": "ephemeral"})

    def test_send_message_requires_key(self):
        with mock.patch.dict("os.environ", {"BEATAPI_API_KEY": ""}, clear=False):
            with self.assertRaises(RuntimeError):
                send_message("Hi", api_key="")

    def test_probe_models_parses_response(self):
        sample = json.dumps({"data": [{"id": "claude-opus-5-5"}, {"id": "claude-sonnet-4-6"}]}).encode("utf-8")
        fake_resp = mock.MagicMock()
        fake_resp.__enter__.return_value.read.return_value = sample
        with mock.patch("urllib.request.urlopen", return_value=fake_resp):
            out = probe_models(api_key="")
        self.assertFalse(out["opus_5_6_detected"])
        self.assertEqual(out["recommended_live_model"], "claude-opus-5-5")
        self.assertIn("claude-opus-5-5", out["live_claude_models"])


if __name__ == "__main__":
    unittest.main()
