"""Exercise Codex adapter preflight and failure handling without a provider."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sesh.providers import AgentRequest
from sesh.providers.codex import CodexProvider, normalize

FLAGS = "--ephemeral --ignore-rules --strict-config --output-schema"


class CodexAdapterTests(unittest.TestCase):
    @patch("sesh.providers.codex.sys.platform", "darwin")
    def test_unsupported_platform(self):
        with self.assertRaisesRegex(ValueError, "requires Linux"):
            CodexProvider(authorized=True)

    @patch("sesh.providers.codex.shutil.which", return_value=None)
    def test_missing_cli(self, _):
        with self.assertRaisesRegex(ValueError, "CLI is unavailable"):
            CodexProvider(authorized=True)

    @patch("sesh.providers.codex.shutil.which", return_value="/trusted/codex")
    @patch("sesh.providers.codex.subprocess.check_output")
    def test_preflight_rejects_incompatible_cli_and_missing_authentication(self, output, _):
        for changed, message in (
            ([subprocess.TimeoutExpired("codex", 5)], "preflight failed"),
            (["--json", "codex-cli test"], "required flags"),
            ([FLAGS, "codex-cli test"], "API_KEY"),
        ):
            with self.subTest(message=message), patch.dict("os.environ", {}, clear=True):
                output.side_effect = changed
                with self.assertRaisesRegex(ValueError, message):
                    CodexProvider(authorized=True)

    @patch("sesh.providers.codex.shutil.which", return_value="/trusted/codex")
    @patch("sesh.providers.codex.subprocess.check_output", side_effect=[FLAGS, "codex-cli test"])
    @patch("sesh.providers.codex._run_bounded")
    def test_adapter_uses_isolated_environment_and_normalizes_stderr_failure(self, process, _, _which):
        def fake_command(args, env, cwd, prompt, timeout):
            self.assertEqual(cwd, workspace)
            self.assertEqual(timeout, 7)
            self.assertEqual(prompt, "Review data")
            self.assertIn("--output-schema", args)
            self.assertIn(str(schema), args)
            self.assertNotIn("CODEX_API_KEY", args)
            self.assertEqual(env["CODEX_API_KEY"], "synthetic-key")
            self.assertNotIn("UNRELATED", env)
            self.assertTrue(Path(env["CODEX_HOME"]).is_dir())
            self.assertNotEqual(Path(env["HOME"]), workspace)
            return 1, b"", b"401 Unauthorized"

        with (
            tempfile.TemporaryDirectory() as directory,
            patch.dict("os.environ", {"CODEX_API_KEY": "synthetic-key", "UNRELATED": "secret"}),
        ):
            workspace = Path(directory)
            schema = workspace / "out.json"
            process.side_effect = fake_command
            provider = CodexProvider(authorized=True)
            result = provider.run(AgentRequest("Review data", "model", workspace, 7, schema))
        self.assertEqual(provider.version, "codex-cli test")
        self.assertEqual(result.error, "authentication")
        self.assertNotIn("secret", repr(result))
        self.assertIn("duration_ms", result.metrics)

    @patch("sesh.providers.codex._run_bounded")
    def test_process_failures_are_classified_with_duration(self, process):
        provider = object.__new__(CodexProvider)
        provider.executable = "/trusted/codex"
        for failure, category in (
            (TimeoutError, "timeout"),
            (OverflowError, "output-limit"),
            (OSError, "provider-unavailable"),
        ):
            with (
                self.subTest(category=category),
                patch.dict("os.environ", {"CODEX_API_KEY": "synthetic-key"}),
            ):
                process.side_effect = failure
                result = provider.run(AgentRequest("data", "model", Path(".").absolute(), 7))
                self.assertEqual(result.error, category)
                self.assertIsNone(result.response)
                self.assertGreaterEqual(result.metrics["duration_ms"], 0)

    def test_normalize_distinguishes_nonstandard_and_missing_data(self):
        def encode(*events):
            return "\n".join(json.dumps(event) for event in events).encode()

        self.assertEqual(normalize(b"[]", 0).error, "invalid-jsonl")
        self.assertEqual(
            normalize(encode({"type": "item.completed", "item": None}), 0).error, "invalid-jsonl"
        )
        self.assertEqual(normalize(encode({"type": "error", "message": "other"}), 1).error, "provider-error")
        result = normalize(
            encode(
                {"type": "item.completed", "item": {}},
                {"type": "item.completed", "item": {"type": "agent_message", "text": "answer"}},
                {"type": "turn.completed", "usage": None},
            ),
            0,
        )
        self.assertEqual(result.response, "answer")
        self.assertNotIn("input_tokens", result.metrics)
