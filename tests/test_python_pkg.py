# [INPUT]: 本地 SDK 与模拟响应
# [OUTPUT]: 版本与客户端行为断言
# [POS]: 离线回归测试
# [PROTOCOL]: 变更时更新此头部，然后检查 AGENTS.md
import importlib.util
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from beatapi_opus_5_6 import (
    DEFAULT_BASE_URL,
    DEFAULT_MODEL,
    __version__,
    build_messages_payload,
    classify_claude_models,
    estimate_cost,
    probe_models,
    send_message,
)

# Load standalone python/probe_models.py to verify parity
_spec = importlib.util.spec_from_file_location("standalone_probe_models", REPO_ROOT / "python" / "probe_models.py")
_standalone_probe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_standalone_probe)


def _mock_probe_response(ids: list[str]):
    sample = json.dumps({"data": [{"id": m} for m in ids]}).encode("utf-8")
    fake_resp = mock.MagicMock()
    fake_resp.__enter__.return_value.read.return_value = sample
    return fake_resp


class TestBeatApiOpus56Package(unittest.TestCase):
    def test_defaults_are_live(self):
        self.assertEqual(__version__, "0.2.1")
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

    def test_probe_models_four_regression_cases(self):
        cases = [
            (
                "only_opus",
                ["claude-opus-5-6", "claude-opus-5-5"],
                True,
                False,
                ["claude-opus-5-6"],
                [],
                "claude-opus-5-6",
            ),
            (
                "only_sonnet",
                ["claude-sonnet-5-6", "claude-opus-5-5"],
                False,
                True,
                [],
                ["claude-sonnet-5-6"],
                "claude-sonnet-5-6",
            ),
            (
                "both",
                ["claude-sonnet-5-6", "claude-opus-5-6", "claude-opus-5-5"],
                True,
                True,
                ["claude-opus-5-6"],
                ["claude-sonnet-5-6"],
                "claude-opus-5-6",
            ),
            (
                "neither",
                ["claude-opus-5-5", "claude-sonnet-5-5"],
                False,
                False,
                [],
                [],
                None,
            ),
            (
                "empty",
                [],
                False,
                False,
                [],
                [],
                None,
            ),
        ]
        for label, ids, exp_opus, exp_sonnet, exp_opus_list, exp_sonnet_list, exp_rec in cases:
            with self.subTest(case=label):
                with mock.patch("urllib.request.urlopen", return_value=_mock_probe_response(ids)):
                    out = probe_models(api_key="")
                self.assertEqual(out["opus_5_6_detected"], exp_opus)
                self.assertEqual(out["sonnet_5_6_detected"], exp_sonnet)
                self.assertEqual(out["opus_5_6_models"], exp_opus_list)
                self.assertEqual(out["sonnet_5_6_models"], exp_sonnet_list)
                self.assertEqual(out["recommended_model"], exp_rec)
                self.assertEqual(out["default_model"], "claude-opus-5-6")

                # Verify standalone python/probe_models.py parity
                standalone_out = _standalone_probe.classify_claude_models(ids)
                self.assertEqual(standalone_out["opus_5_6_detected"], exp_opus)
                self.assertEqual(standalone_out["sonnet_5_6_detected"], exp_sonnet)
                self.assertEqual(standalone_out["opus_5_6_models"], exp_opus_list)
                self.assertEqual(standalone_out["sonnet_5_6_models"], exp_sonnet_list)
                self.assertEqual(standalone_out["recommended_model"], exp_rec)
                self.assertEqual(standalone_out["default_model"], "claude-opus-5-6")

                # Verify classify_claude_models helper directly
                helper_out = classify_claude_models(ids)
                self.assertEqual(helper_out["recommended_model"], exp_rec)


if __name__ == "__main__":
    unittest.main()
