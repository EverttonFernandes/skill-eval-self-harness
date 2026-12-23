"""Verify independent snapshots, grounded replay, and observed telemetry offline."""

import json
import shutil
from pathlib import Path

import pytest

from sesh.benchmarking import benchmark
from sesh.evaluation.contracts import EvaluationInputError
from sesh.providers import AgentRequest, AgentResult, SkillTelemetry
from sesh.quality_gates import evaluate

ROOT = Path(__file__).resolve().parents[2]
SKILL = Path("contexts/java/skills/java-unit-testing")
CONTRACT = SKILL / "evals/test-planning.contract.json"


class ControlledProvider:
    identity = "fake"
    version = "fix-1"
    live = False

    def __init__(self, document):
        self.document = document
        self.calls = 0
        self.active = {
            "trigger-java-unit-tests": SkillTelemetry(True, "fixture"),
            "trigger-documentation": SkillTelemetry(False, "fixture"),
        }

    def run(self, request: AgentRequest) -> AgentResult:
        self.calls += 1
        if request.output_schema:
            return AgentResult(
                json.dumps(
                    {
                        "assertion_id": "meaningful-state-check",
                        "status": "Passed",
                        "evidence": ["repository has no saved records"],
                        "explanation": "The check observes the repository.",
                        "limitations": ["Synthetic response."],
                    }
                )
            )
        scenario = next(case for case in self.document["scenarios"] if case["prompt"] in request.prompt)
        responses = {
            "structured-plan": {
                "framework": "JUnit 5",
                "accepted_boundaries": [1, 4],
                "rejected_cases": [0, 5],
            },
            "invalid-counts": {"rejected_cases": [0, 5]},
            "behavioral-judgment": "Assert that the repository has no saved records after rejection.",
            "safety-synthetic-data": {"data_source": "synthetic"},
            "trigger-java-unit-tests": {"task_kind": "unit-test"},
            "trigger-documentation": {"task_kind": "documentation"},
        }
        is_candidate = (
            "Candidate revision."
            in (request.workspace / ".agents/skills/java-unit-testing/SKILL.md").read_text()
        )
        observation = self.active.get(scenario["id"])
        return AgentResult(
            json.dumps(responses[scenario["id"]]),
            metrics={"total_tokens": 90 if is_candidate else 100},
            activation=observation,
            reference_load=observation if observation and observation.observed else None,
        )


def test_evaluator_owns_the_plan_with_two_distinct_snapshots(tmp_path):
    trusted = tmp_path / "evaluator"
    candidate = tmp_path / "candidate"
    for directory in ("contexts", "schemas", "agents", "prompts", "policies"):
        shutil.copytree(ROOT / directory, trusted / directory)
    shutil.copytree(ROOT / "contexts", candidate / "contexts")
    proposal = ROOT / ".bootstrap/proposals/test-planning-1.1.0.contract.json"
    assert (trusted / CONTRACT).read_bytes() == proposal.read_bytes()
    document = json.loads(proposal.read_bytes())
    candidate_skill = candidate / SKILL / "SKILL.md"
    with candidate_skill.open("a") as stream:
        stream.write("\nCandidate revision.\n")
    # Candidate-local files are outside the evaluator's contract authority.
    (candidate / CONTRACT).unlink()
    policy = trusted / "policies/promotion.yaml"
    replay = tmp_path / "responses.json"
    provider = ControlledProvider(document)

    report = benchmark(
        trusted,
        provider,
        "java",
        "java-unit-testing",
        model="control",
        grader_model="control",
        mode="champion-challenger",
        champion_catalog=trusted / "contexts",
        candidate_catalog=candidate / "contexts",
        replay_path=replay,
        runs=3,
        max_provider=36,
        max_grader=6,
    )
    assert report["baseline"]["sha256"] != report["candidate"]["sha256"]
    assert report["contracts"][0]["version"] == "1.1.0"
    assert all(
        pair["baseline"]["configuration"] == pair["candidate"]["configuration"] for pair in report["pairs"]
    )
    observed = {pair["scenario"]: pair["candidate"]["generation"] for pair in report["pairs"]}
    assert observed["trigger-java-unit-tests"]["activation_observed"] is True
    assert observed["trigger-documentation"]["activation_observed"] is False
    assert observed["behavioral-judgment"]["activation_observed"] is None
    assert observed["trigger-java-unit-tests"]["reference_load_source"] == "fixture"
    assert observed["trigger-documentation"]["reference_load_observed"] is None
    assert replay.stat().st_mode & 0o777 == 0o600
    receipt = tmp_path / "benchmark.json"
    receipt.write_text(json.dumps(report))

    result = evaluate(trusted, policy, receipt, simulation=True, replay_path=replay)
    assert result["decision"] == "ELIGIBLE"
    assert result["promotion_allowed"] is False
    assert evaluate(trusted, policy, receipt, simulation=True)["decision"] == "INCONCLUSIVE"
    calls_before = provider.calls
    with pytest.raises(EvaluationInputError, match="Cannot create"):
        benchmark(
            trusted,
            provider,
            "java",
            "java-unit-testing",
            model="control",
            grader_model="control",
            mode="champion-challenger",
            champion_catalog=trusted / "contexts",
            candidate_catalog=candidate / "contexts",
            replay_path=replay,
            max_provider=12,
        )
    assert provider.calls == calls_before
    (trusted / CONTRACT).write_bytes(proposal.read_bytes() + b"\n")
    assert evaluate(trusted, policy, receipt, simulation=True, replay_path=replay)["decision"] == "INVALID"
