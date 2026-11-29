"""Exercise the real Catalog, Evaluation, Benchmarking, and Promotion Policy boundaries."""

import json
import subprocess
import sys
from pathlib import Path

from sesh.quality_gates import evaluate

ROOT = Path(__file__).resolve().parents[2]


def test_quality_gate_consumes_a_real_offline_benchmark_report(tmp_path):
    benchmark = subprocess.run(
        [sys.executable, "-m", "sesh.benchmarking"], cwd=ROOT, capture_output=True, check=True, timeout=15
    )
    report_path = tmp_path / "benchmark.json"
    report_path.write_bytes(benchmark.stdout)
    result = evaluate(ROOT, ROOT / "policies/promotion.yaml", report_path, simulation=True)
    assert result["decision"] == "INCONCLUSIVE"
    assert result["promotion_allowed"] is False
    assert result["benchmark"]["id"] == json.loads(benchmark.stdout)["benchmark_id"]
    gates = {gate["id"]: gate for gate in result["gates"]}
    assert gates["integrity"]["status"] == "passed"
    assert gates["evidence"]["observed"]["missing_categories"] == ["safety", "trigger"]

    command = subprocess.run(
        [sys.executable, "-m", "sesh.quality_gates", str(report_path), "--simulation"],
        cwd=ROOT,
        capture_output=True,
        timeout=15,
    )
    assert command.returncode == 1
    assert json.loads(command.stdout) == result
