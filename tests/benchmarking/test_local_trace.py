"""Verify isolated fixture observations without agent calls."""

from pathlib import Path

import pytest

from sesh.benchmarking import benchmark
from sesh.benchmarking.__main__ import FakeProvider, trace_java_fixture
from sesh.benchmarking.trace import LocalTrace
from sesh.benchmarking.workspace import Snapshot
from sesh.evaluation.contracts import EvaluationInputError

ROOT = Path(__file__).resolve().parents[2]


def test_reads_do_not_imply_selection_and_only_snapshot_files_are_reported(tmp_path):
    snapshot = Snapshot("example", ((Path("SKILL.md"), b"private"), (Path("references/a.md"), b"text")))
    snapshot.materialize(tmp_path)
    trace = LocalTrace(tmp_path, snapshot)
    assert trace.observations() == {}
    assert trace.read("SKILL.md") == b"private"
    assert trace.observations()["activation_observed"] is None
    assert trace.observations()["skill_file_read"] is True
    assert "private" not in str(trace.observations())
    for name in ("../secret", "references/other.md"):
        with pytest.raises(EvaluationInputError):
            trace.read(name)
    reference = tmp_path / ".agents/skills/example/references/a.md"
    reference.write_bytes(b"changed")
    with pytest.raises(EvaluationInputError, match="frozen snapshot"):
        trace.read("references/a.md")
    assert trace.observations()["references_loaded"] == []
    with pytest.raises(EvaluationInputError):
        trace.select("another-skill")
    trace.select("example")
    with pytest.raises(EvaluationInputError):
        trace.select(None)


def test_trace_is_bound_to_the_arm_and_live_providers_are_rejected():
    provider = FakeProvider(ROOT)
    args = (ROOT, provider, "java", "java-unit-testing")
    options = dict(model="fake", grader_model="fake", trace_fixture=trace_java_fixture)
    report = benchmark(*args, **options)
    by_id = {pair["scenario"]: pair for pair in report["pairs"]}
    for scenario, active in (("trigger-java-unit-tests", True), ("trigger-documentation", False)):
        pair = by_id[scenario]
        assert pair["baseline"]["generation"]["activation_observed"] is None
        generation = pair["candidate"]["generation"]
        assert generation["snapshot_sha256"] == report["candidate"]["sha256"]
        assert generation["activation_observed"] is active
        assert generation["reference_load_observed"] is active
    assert by_id["structured-plan"]["candidate"]["generation"]["reference_load_observed"] is None
    provider.live = True
    with pytest.raises(EvaluationInputError, match="offline"):
        benchmark(*args, **options, live_authorized=True)
