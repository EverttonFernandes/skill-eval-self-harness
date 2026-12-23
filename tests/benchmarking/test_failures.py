"""Test benchmark input validation, incomplete results, and grader errors."""

import copy
import unittest
from pathlib import Path

from sesh.benchmarking import benchmark
from sesh.benchmarking.__main__ import FakeProvider
from sesh.benchmarking.comparison import compare
from sesh.benchmarking.workspace import resolve_skill, snapshot
from sesh.evaluation import EvaluationInputError
from sesh.providers import AgentResult

ROOT = Path(__file__).resolve().parents[2]


class BenchmarkFailureTests(unittest.TestCase):
    def execute(self, provider=None, **kwargs):
        options = {"model": "test", "grader_model": "test"} | kwargs
        return benchmark(ROOT, provider or FakeProvider(ROOT), "java", "java-unit-testing", **options)

    def test_rejects_invalid_options_before_reading_catalog(self):
        provider = FakeProvider(ROOT)
        for options, diagnostic in (
            ({"model": " "}, "models must be explicit"),
            ({"grader_model": ""}, "models must be explicit"),
            ({"runs": 0}, "Invalid execution limits"),
            ({"timeout": 601}, "Invalid execution limits"),
            ({"max_provider": -1}, "Invalid execution limits"),
            ({"max_grader": -1}, "Invalid execution limits"),
            ({"mode": "unrecognized"}, "Unsupported benchmark mode"),
        ):
            with self.subTest(options=options), self.assertRaisesRegex(EvaluationInputError, diagnostic):
                self.execute(provider, **options)
        provider.live = True
        with self.assertRaisesRegex(EvaluationInputError, "authorization"):
            self.execute(provider)

    def test_invalid_response_and_absent_response_do_not_reach_grader(self):
        class MissingOutput(FakeProvider):
            def __init__(self, response):
                self.response = response

            def run(self, request):
                if request.output_schema:
                    raise AssertionError("Grader must not receive missing or invalid output.")
                return AgentResult(self.response)

        for response, error in ((None, "missing-response"), ("`not-json`", "invalid-response-json")):
            with self.subTest(error=error):
                report = self.execute(MissingOutput(response))
                self.assertEqual(report["pairs"][0]["baseline"]["error"], error)
                self.assertEqual(report["calls"]["grading"], 0)
                self.assertEqual(report["comparison"]["counts"]["incomplete"], 6)

    def test_grader_operational_error_stops_later_calls(self):
        class BrokenGrader(FakeProvider):
            def run(self, request):
                return AgentResult(error="timeout") if request.output_schema else super().run(request)

        report = self.execute(BrokenGrader(ROOT))
        pair = next(pair for pair in report["pairs"] if pair["scenario"] == "behavioral-judgment")
        self.assertEqual(report["stopped"], "timeout")
        self.assertIsNone(pair["candidate"])
        self.assertEqual(pair["baseline"]["evaluation"]["status"], "Error")

    def test_comparison_flags_mismatched_assertions_and_measures_available_deltas(self):
        pairs = copy.deepcopy(self.execute()["pairs"])
        pairs[0]["baseline"]["evaluation"]["assertions"].pop()
        pairs[1]["baseline"]["generation"]["metrics"] = {"duration_ms": 15}
        pairs[1]["candidate"]["generation"]["metrics"] = {"duration_ms": 10}
        report = compare(pairs)
        self.assertEqual(report["counts"]["incompatible"], 1)
        latency = report["metric_differences"]["generation"]["duration_ms"]
        self.assertEqual((latency["mean"], latency["observations"], latency["missing"]), (-5, 1, 5))

    def test_missing_or_unsafe_snapshot_resources_are_rejected(self):
        with self.assertRaisesRegex(EvaluationInputError, "Invalid Skill catalog"):
            resolve_skill(ROOT / "absent", "java", "java-unit-testing")
        with self.assertRaisesRegex(EvaluationInputError, "not found"):
            resolve_skill(ROOT / "contexts", "java", "absent")
        skill = resolve_skill(ROOT / "contexts", "java", "java-unit-testing")
        from dataclasses import replace

        with self.assertRaisesRegex(EvaluationInputError, "Markdown References only"):
            snapshot(replace(skill, references=(skill.path / "fixture.json",)))
