"""Exercise the real Catalog, Evaluation, Benchmarking, and Promotion Policy boundaries."""

import json
import subprocess
import sys
from pathlib import Path

from sesh.quality_gates import evaluate

ROOT = Path(__file__).resolve().parents[2]


def test_local_trace_distinguishes_selection_reads_and_unknown(tmp_path):
    run = subprocess.run(
        [sys.executable, "-m", "sesh.benchmarking", "--trace-fixture"],
        cwd=ROOT,
        capture_output=True,
        timeout=15,
    )
    assert run.returncode == 0, run.stderr
    report = json.loads(run.stdout)
    observations = {p["scenario"]: p["candidate"]["generation"] for p in report["pairs"]}
    positive = observations["trigger-java-unit-tests"]
    assert positive["activation_observed"] is True
    assert positive["activation_source"] == "fixture"
    assert positive["skill_file_read"] is True
    assert positive["references_loaded"] == ["references/testing-patterns.md"]
    assert positive["reference_load_observed"] is True
    negative = observations["trigger-documentation"]
    assert negative["activation_observed"] is False
    assert negative["skill_file_read"] is False
    assert negative["references_loaded"] == []
    assert observations["structured-plan"]["activation_observed"] is None
    assert all(p["baseline"]["generation"]["activation_observed"] is None for p in report["pairs"])
    path = tmp_path / "report.json"
    path.write_bytes(run.stdout)
    result = evaluate(ROOT, ROOT / "policies/promotion.yaml", path, simulation=True)
    assert result["promotion_allowed"] is False
    assert next(g for g in result["gates"] if g["id"] == "trigger")["status"] == "passed"


def test_smoke_preserves_contract_and_cannot_promote_partial_evidence(tmp_path):
    scenarios = ["behavioral-judgment", "trigger-java-unit-tests", "trigger-documentation"]
    command = [sys.executable, "-m", "sesh.benchmarking", "--smoke-scenarios", *scenarios]
    process = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=15)
    assert process.returncode == 0, process.stderr
    report = json.loads(process.stdout)
    assert report["calls"] == {"generation": 6, "grading": 2}
    assert [pair["scenario"] for pair in report["pairs"]] == scenarios
    path = tmp_path / "smoke.json"
    path.write_bytes(process.stdout)
    result = evaluate(ROOT, ROOT / "policies/promotion.yaml", path, simulation=True)
    assert result["decision"] == "INCONCLUSIVE"
    assert result["promotion_allowed"] is False
    assert next(g for g in result["gates"] if g["id"] == "integrity")["status"] == "passed"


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
    assert gates["evidence"]["observed"]["missing_categories"] == []

    command = subprocess.run(
        [sys.executable, "-m", "sesh.quality_gates", str(report_path), "--simulation"],
        cwd=ROOT,
        capture_output=True,
        timeout=15,
    )
    assert command.returncode == 1
    assert json.loads(command.stdout) == result
