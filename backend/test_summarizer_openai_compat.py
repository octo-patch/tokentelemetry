import json
import unittest
from unittest.mock import patch

from summarizers.openai_compat import (
    MINIMAX_MODEL_IDS,
    OpenAICompatSummarizer,
)


class MiniMaxRoutingTests(unittest.TestCase):
    def test_global_openai_route(self):
        summarizer = OpenAICompatSummarizer(
            model="MiniMax-M3",
            config={
                "provider": "minimax",
                "region": "global_en",
                "protocol": "openai",
                "api_key": "test-key",
                "enable_thinking": True,
            },
        )
        calls = []

        def post(url, payload, timeout):
            calls.append((url, payload, timeout))
            return json.dumps({"choices": [{"message": {"content": "ready"}}]})

        with patch.object(summarizer, "_post", side_effect=post):
            self.assertEqual(summarizer.summarize("Summarize this", timeout=7), "ready")

        self.assertEqual(calls[0][0], "https://api.minimax.io/v1/chat/completions")
        self.assertEqual(calls[0][1]["model"], "MiniMax-M3")
        self.assertEqual(calls[0][1]["thinking"], {"type": "adaptive"})
        self.assertNotIn("presence_penalty", calls[0][1])
        self.assertEqual(calls[0][2], 7)

    def test_cn_anthropic_route(self):
        summarizer = OpenAICompatSummarizer(
            model="MiniMax-M3",
            config={
                "provider": "minimax",
                "region": "cn_zh",
                "protocol": "anthropic",
                "api_key": "test-key",
            },
        )
        calls = []

        def post(url, payload, timeout):
            calls.append((url, payload, timeout))
            return json.dumps(
                {
                    "content": [
                        {"type": "thinking", "thinking": "internal"},
                        {"type": "text", "text": "ready"},
                    ]
                }
            )

        with patch.object(summarizer, "_post", side_effect=post):
            self.assertEqual(summarizer.summarize("Summarize this"), "ready")

        self.assertEqual(calls[0][0], "https://api.minimaxi.com/anthropic/v1/messages")
        self.assertEqual(calls[0][1]["model"], "MiniMax-M3")
        self.assertEqual(calls[0][1]["thinking"], {"type": "disabled"})

    def test_m27_does_not_send_a_thinking_override(self):
        summarizer = OpenAICompatSummarizer(
            model="MiniMax-M2.7",
            config={
                "provider": "minimax",
                "region": "global_en",
                "protocol": "anthropic",
                "enable_thinking": False,
            },
        )
        payloads = []

        def post(url, payload, timeout):
            payloads.append(payload)
            return json.dumps({"content": [{"type": "text", "text": "ready"}]})

        with patch.object(summarizer, "_post", side_effect=post):
            self.assertEqual(summarizer.summarize("Summarize this"), "ready")

        self.assertNotIn("thinking", payloads[0])

    def test_target_model_ids_are_explicit(self):
        self.assertEqual(MINIMAX_MODEL_IDS, ("MiniMax-M3", "MiniMax-M2.7"))


if __name__ == "__main__":
    unittest.main()
