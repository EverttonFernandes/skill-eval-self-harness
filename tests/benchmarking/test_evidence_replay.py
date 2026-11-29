"""Verify protected replay exports and provider evidence at unit boundaries."""

import json
import shutil
from pathlib import Path

import pytest

from sesh.benchmarking import benchmark
from sesh.benchmarking.__main__ import FakeProvider
from sesh.benchmarking.grading import grade
from sesh.benchmarking.replay import read_replay, reserve_replay, write_replay
from sesh.evaluation.contracts import EvaluationInputError, digest, schema_validator
from sesh.providers import AgentResult, SkillTelemetry

ROOT = Path(__file__).resolve().parents[2]


def test_replay_is_private_exclusive_and_validated(tmp_path):
    path = tmp_path / "authorized.json"
    raw = json.dumps("Synthetic output")
    responses = {digest(raw.encode()): raw}
    with reserve_replay(path) as stream:
        write_replay(stream, responses)
    assert path.stat().st_mode & 0o777 == 0o600
    assert read_replay(path) == responses
    with pytest.raises(EvaluationInputError, match="Cannot create"):
        with reserve_replay(path):
            pytest.fail("Existing replay file should never be opened.")
    assert read_replay(path) == responses
    path.write_text(json.dumps({key: "Changed response" for key in responses}))
    with pytest.raises(EvaluationInputError, match="fingerprint"):
        read_replay(path)


def test_replay_budget_fails_before_creating_output(tmp_path, monkeypatch):
    path = tmp_path / "out"
    monkeypatch.setattr("sesh.benchmarking.replay.MAX_ARTIFACT_BYTES", 5)
    with pytest.raises(EvaluationInputError, match="exceeds"):
        with reserve_replay(path) as stream:
            write_replay(stream, {"example": "This is too long"})
    assert not path.exists()


@pytest.mark.parametrize("reason", ["empty", "unrelated", "different-assertion"])
def test_grader_requires_evidence_from_candidate_response(reason):
    class Grader(FakeProvider):
        def run(self, request):
            return AgentResult(
                json.dumps(
                    {
                        "assertion_id": "other" if reason == "different-assertion" else "example",
                        "status": "Passed",
                        "evidence": {
                            "empty": [],
                            "unrelated": ["Different output"],
                            "different-assertion": ["Observed behavior"],
                        }[reason],
                        "explanation": "Controlled example.",
                        "limitations": [],
                    }
                )
            )

    entry, evidence = grade(
        Grader(ROOT),
        "fake",
        30,
        "Judge the response.",
        "$grading_input",
        schema_validator(ROOT / "schemas", "grading-result"),
        {"prompt": "Describe the behavior.", "expected_behavior": "Include evidence."},
        {"id": "example", "criterion": "Check the behavior."},
        "Observed behavior",
        candidate_response_sha256="1" * 64,
    )
    assert entry["status"] == "Error"
    assert evidence["error"] == "invalid-grade"


def test_benchmark_captures_telemetry_without_inference_and_exports_responses(tmp_path):
    class Observed(FakeProvider):
        def run(self, request):
            result = super().run(request)
            if request.output_schema:
                return result
            active = (request.workspace / ".agents").exists()
            return AgentResult(
                result.response,
                activation=SkillTelemetry(active, "fixture"),
                reference_load=SkillTelemetry(False, "fixture"),
            )

    candidate = tmp_path / "candidate"
    shutil.copytree(ROOT / "contexts", candidate)
    with (candidate / "java/skills/java-unit-testing/SKILL.md").open("a") as stream:
        stream.write("\nUpdated candidate.\n")
    path = tmp_path / "replay.json"
    report = benchmark(
        ROOT,
        Observed(ROOT),
        "java",
        "java-unit-testing",
        model="fake",
        grader_model="fake",
        candidate_catalog=candidate,
        replay_path=path,
    )
    pair = report["pairs"][0]
    assert pair["baseline"]["generation"]["activation_observed"] is False
    assert pair["candidate"]["generation"]["activation_observed"] is True
    assert pair["candidate"]["generation"]["activation_source"] == "fixture"
    assert pair["candidate"]["generation"]["reference_load_observed"] is False
    assert pair["candidate"]["generation"]["response_sha256"] in read_replay(path)


def test_replay_rejects_surrogates(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps({"1" * 64: "\ud800"}))
    with pytest.raises(EvaluationInputError, match="UTF-8"):
        read_replay(path)
