"""Run the benchmark entry point with the real engine and an offline provider."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class BenchmarkIntegrationTests(unittest.TestCase):
    def test_public_offline_command_reports_paired_results(self):
        run = subprocess.run(
            [sys.executable, "-m", "sesh.benchmarking"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=15,
        )
        report = json.loads(run.stdout)
        self.assertEqual(report["execution"], "fake")
        self.assertEqual(report["calls"], {"generation": 12, "grading": 2})
        self.assertEqual(report["comparison"]["counts"]["preserved"], 8)
        self.assertEqual(report["comparison"]["counts"]["incomplete"], 1)
