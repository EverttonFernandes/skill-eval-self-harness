"""Test CLI dispatch, output, and exit codes in process."""

import contextlib
import io
import json
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sesh.benchmarking import __main__ as benchmark_cli
from sesh.evaluation import __main__ as evaluation_cli

EVALUATION_RESULT = [
    {
        "scenarios": [
            {"status": status}
            for status in ("Passed", "Failed", "Not Executed", "Passed", "Passed", "Passed")
        ]
    }
]
BENCHMARK_RESULT = {"execution": "fake", "stopped": None}


class EntrypointTests(unittest.TestCase):
    def test_evaluation_cli_dispatches_and_serializes_the_engine_result(self):
        with (
            patch.object(sys, "argv", ["evaluate"]),
            patch.object(evaluation_cli, "read_artifact", return_value=b"fixture"),
            patch.object(evaluation_cli, "evaluate_skill", return_value=EVALUATION_RESULT) as engine,
            contextlib.redirect_stdout(io.StringIO()) as stdout,
        ):
            self.assertEqual(evaluation_cli.main(), 0)
        self.assertEqual(json.loads(stdout.getvalue()), EVALUATION_RESULT)
        self.assertEqual(engine.call_args.args[2:], ("java", "java-unit-testing", b"fixture"))
        self.assertEqual(engine.call_args.kwargs["origin"], "synthetic")

    def test_evaluation_bad_root_exits_with_input_error(self):
        with tempfile.TemporaryDirectory() as directory:
            with (
                patch.object(Path, "cwd", return_value=Path(directory)),
                patch.object(sys, "argv", ["evaluate"]),
                contextlib.redirect_stderr(io.StringIO()) as stderr,
                self.assertRaises(SystemExit) as caught,
            ):
                evaluation_cli.main()
        self.assertEqual(caught.exception.code, 2)
        self.assertIn("Evaluation input error", stderr.getvalue())

    def test_evaluation_surfaces_unexpected_scenario_outcomes(self):
        with (
            patch.object(sys, "argv", ["evaluate"]),
            patch.object(
                evaluation_cli, "evaluate_skill", return_value=[{"scenarios": [{"status": "Passed"}]}]
            ),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(evaluation_cli.main(), 1)

    def test_benchmark_defaults_to_fake_and_requires_models_for_live(self):
        with (
            patch.object(sys, "argv", ["benchmark"]),
            patch.object(benchmark_cli, "FakeProvider") as provider,
            patch.object(benchmark_cli, "CodexProvider") as live,
            patch.object(benchmark_cli, "benchmark", return_value=BENCHMARK_RESULT) as engine,
            contextlib.redirect_stdout(io.StringIO()) as stdout,
        ):
            self.assertEqual(benchmark_cli.main(), 0)
        self.assertEqual(json.loads(stdout.getvalue()), BENCHMARK_RESULT)
        self.assertIs(engine.call_args.args[1], provider.return_value)
        self.assertFalse(engine.call_args.kwargs["live_authorized"])
        live.assert_not_called()
        with (
            patch.object(sys, "argv", ["benchmark", "--live"]),
            patch.object(benchmark_cli, "CodexProvider") as provider,
            contextlib.redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit) as caught,
        ):
            benchmark_cli.main()
        self.assertEqual(caught.exception.code, 2)
        provider.assert_not_called()

    def test_benchmark_dispatches_live_only_through_adapter_and_surfaces_preflight_error(self):
        args = ["benchmark", "--live", "--model", "test", "--grader-model", "test"]
        with (
            patch.object(sys, "argv", args),
            patch.object(benchmark_cli, "CodexProvider", side_effect=ValueError("Missing key.")) as provider,
            contextlib.redirect_stderr(io.StringIO()) as stderr,
            self.assertRaises(SystemExit) as caught,
        ):
            benchmark_cli.main()
        provider.assert_called_once_with(authorized=True)
        self.assertIn("Missing key.", stderr.getvalue())
        self.assertEqual(caught.exception.code, 2)

    def test_module_invocations_exit_successfully(self):
        for module, engine, result in (
            ("sesh.evaluation.__main__", "sesh.evaluation.evaluate_skill", EVALUATION_RESULT),
            ("sesh.benchmarking.__main__", "sesh.benchmarking.benchmark", BENCHMARK_RESULT),
        ):
            with (
                self.subTest(module=module),
                patch.dict(sys.modules),
                patch(engine, return_value=result),
                patch.object(sys, "argv", [module]),
                contextlib.redirect_stdout(io.StringIO()),
                self.assertRaises(SystemExit) as caught,
            ):
                sys.modules.pop(module, None)
                runpy.run_module(module, run_name="__main__")
            self.assertEqual(caught.exception.code, 0)
