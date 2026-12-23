"""Exercise Codex serialization, normalization, and execution limits offline."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sesh.providers import AgentRequest
from sesh.providers.codex import CodexProvider, _run_bounded, normalize


def stream(*events):
    return "\n".join(json.dumps(event) for event in events).encode()


class CodexTests(unittest.TestCase):
    def test_unknown_event_labels_and_self_reports_cannot_supply_telemetry(self):
        result = normalize(
            stream(
                {"type": "secret-event"},
                {"type": "item.completed", "item": {"type": "secret-type"}},
                {"type": "item.completed", "item": {"type": "agent_message", "text": "Skill activated"}},
                {"type": "turn.completed"},
            ),
            0,
        )
        self.assertNotIn("secret", str(result.events))
        self.assertIsNone(result.activation)
        self.assertIsNone(result.reference_load)

    def test_last_agent_message_and_nonoverlapping_tokens(self):
        result = normalize(
            stream(
                {"type": "item.completed", "item": {"id": "tool", "type": "command_execution"}},
                {"type": "item.completed", "item": {"type": "agent_message", "text": "final"}},
                {
                    "type": "turn.completed",
                    "usage": {"input_tokens": 10, "cached_input_tokens": 4, "output_tokens": 3},
                },
            ),
            0,
        )
        self.assertEqual(result.response, "final")
        self.assertEqual(result.metrics["total_tokens"], 13)
        self.assertEqual(result.metrics["tool_calls"], 1)
        self.assertNotIn("text", result.events[1])

    def test_missing_usage_is_not_reported_as_zero(self):
        result = normalize(
            stream(
                {"type": "item.completed", "item": {"type": "agent_message", "text": "{}"}},
                {"type": "turn.completed"},
            ),
            0,
        )
        self.assertNotIn("input_tokens", result.metrics)
        self.assertNotIn("total_tokens", result.metrics)

    def test_failed_or_invalid_events(self):
        self.assertEqual(normalize(b"invalid", 0).error, "invalid-jsonl")
        self.assertEqual(normalize(stream({"type": "turn.completed"}), 0).error, "incomplete-turn")
        for detail, error in (("401 Unauthorized", "authentication"), ("429 Rate limit", "rate-limit")):
            self.assertEqual(
                normalize(stream({"type": "turn.failed", "error": {"message": detail}}), 1).error, error
            )

    def test_command_is_noninteractive_and_prompt_is_not_an_argument(self):
        provider = object.__new__(CodexProvider)
        provider.executable = "/trusted/codex"
        args = provider.command(AgentRequest("untrusted prompt", "model", Path("/temporary/workspace"), 10))
        self.assertIn("--ephemeral", args)
        self.assertIn("never", args)
        self.assertIn("permissions.benchmark.network.enabled=false", args)
        self.assertNotIn("untrusted prompt", args)
        self.assertEqual(args[-1], "-")

    def test_live_preflight_requires_opt_in(self):
        with self.assertRaisesRegex(ValueError, "authorization"):
            CodexProvider(authorized=False)

    @unittest.skipUnless(sys.platform == "linux", "Linux process groups required.")
    def test_timeout_and_combined_output_bound(self):
        with tempfile.TemporaryDirectory() as directory:
            cwd = Path(directory)
            with self.assertRaises(TimeoutError):
                _run_bounded([sys.executable, "-c", "import time; time.sleep(3)"], {}, cwd, "", 1)
            with patch("sesh.providers.codex.MAX_OUTPUT", 10), self.assertRaises(OverflowError):
                _run_bounded([sys.executable, "-c", "print('a' * 100)"], {}, cwd, "", 3)
            code, stdout, stderr = _run_bounded(
                [sys.executable, "-c", "import sys; print(input()); print('warning', file=sys.stderr)"],
                {},
                cwd,
                "request",
                3,
            )
            self.assertEqual((code, stdout, stderr), (0, b"request\n", b"warning\n"))
