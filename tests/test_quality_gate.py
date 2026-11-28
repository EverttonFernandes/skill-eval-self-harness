"""Deterministic checks for the Development Harness coverage policy."""

import contextlib
import io
import unittest

from scripts.check_coverage import check_coverage


def report(lines: int, branches: int, total: int = 100) -> dict:
    return {
        "meta": {"branch_coverage": True},
        "totals": {
            "covered_lines": lines,
            "num_statements": total,
            "covered_branches": branches,
            "num_branches": total,
        },
    }


class QualityGateTests(unittest.TestCase):
    def test_coverage_floor_is_independent(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(check_coverage(report(95, 95)))
            self.assertFalse(check_coverage(report(100, 94)))
            self.assertFalse(check_coverage(report(94, 100)))
            self.assertFalse(check_coverage(report(100_000, 94_999, 100_000)))

    def test_rejects_missing_or_invalid_branch_measurement(self):
        missing = report(100, 100)
        missing["meta"]["branch_coverage"] = False
        with self.assertRaisesRegex(ValueError, "measure branch"):
            check_coverage(missing)
        with self.assertRaisesRegex(ValueError, "Invalid branch"):
            check_coverage(report(100, 101))

    def test_workflow_keeps_test_failure_visible_and_publishes_evidence(self):
        from pathlib import Path

        import yaml

        workflow_path = Path(__file__).resolve().parents[1] / ".github/workflows/python-quality.yml"
        workflow = yaml.load(workflow_path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
        self.assertEqual(set(workflow["on"]), {"pull_request"})
        steps = {step["name"]: step for step in workflow["jobs"]["quality"]["steps"] if "name" in step}
        unit = steps["Unit tests and coverage evidence"]
        self.assertNotIn("continue-on-error", unit)
        self.assertIn("--ignore=tests/integration", unit["run"])
        self.assertNotIn("||", unit["run"])
        self.assertIn("scripts/check_coverage.py", steps["Independent coverage floors"]["run"])
        self.assertEqual(steps["Publish quality evidence"]["if"], "${{ always() }}")
