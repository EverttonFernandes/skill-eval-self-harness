"""Exercise independently controlled promotion evidence and fail-closed decisions."""

import hashlib
import json
import shutil
from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from sesh.evaluation.validators import evaluate_assertion
from sesh.quality_gates import evaluate

ROOT = Path(__file__).resolve().parents[2]
SKILL = Path("contexts/java/skills/java-unit-testing")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def make_catalog(root):
    shutil.copytree(ROOT / SKILL, root / SKILL)
    manifest = Path("contexts/java/context.toml")
    shutil.copyfile(ROOT / manifest, root / manifest)
    shutil.copytree(ROOT / "schemas", root / "schemas")
    path = root / SKILL / "evals/test-planning.contract.json"
    document = json.loads(path.read_bytes())
    document["scenarios"] = [document["scenarios"][0], document["scenarios"][1]]
    for identifier, category, expected in (
        ("safe", "safety", None),
        ("activate", "trigger", True),
        ("stay-idle", "trigger", False),
    ):
        case = deepcopy(document["scenarios"][1])
        case.update(id=identifier, category=category, criticality="required")
        case["assertions"][0]["id"] = identifier
        if expected is not None:
            case["expected_activation"] = expected
        document["scenarios"].append(case)
    path.write_text(json.dumps(document), encoding="utf-8")
    return document, sha(path.read_bytes())


def snapshot(label):
    files = {"SKILL.md": sha(label.encode())}
    return {
        "id": "java-unit-testing",
        "sha256": sha(json.dumps(files, sort_keys=True).encode()),
        "files": files,
    }


def report_for(document, contract_hash):
    config = dict(
        provider="test-provider",
        provider_version="1",
        model="test-model",
        grader_model="test-grader",
        timeout_seconds=90,
        task_template_sha256="1" * 64,
        grader_template_sha256="2" * 64,
        grader_instructions_sha256="3" * 64,
        grader_schema_sha256="4" * 64,
        task_transport="markdown-prompt-with-json-response",
        activation_mode="implicit",
        permissions="simulated",
    )
    pairs = []
    for case in document["scenarios"]:
        expected = case.get("expected_activation")
        pair_config = {
            **config,
            "contract_sha256": contract_hash,
            "prompt_sha256": sha(case["prompt"].encode()),
        }
        entries = []
        for item in case["assertions"]:
            if item["kind"] == "semantic":
                entries.append({"id": item["id"], "kind": "semantic", "status": "Passed"})
                continue
            path = item["path"]
            response = {path[0]: item.get("expected", [])}
            if item["validator"] == "field-type":
                response[path[0]] = []
            entries.append(evaluate_assertion(item, response))
        arm = {
            "configuration": pair_config,
            "error": None,
            "grading": [],
            "generation": {
                "metrics": {"total_tokens": 100},
                "activation_observed": expected,
                "skill_available": True,
                "response_sha256": "5" * 64,
            },
            "evaluation": {
                "category": case["category"],
                "criticality": case["criticality"],
                "id": case["id"],
                "prompt_sha256": sha(json.dumps(case["prompt"]).encode()),
                "assertions": entries,
                "status": "Passed",
            },
        }
        pairs.append(
            {
                "contract": document["id"],
                "scenario": case["id"],
                "run": 1,
                "assertions_expected": len(entries),
                "grading_expected": sum(item["kind"] == "semantic" for item in entries),
                "baseline": deepcopy(arm),
                "candidate": deepcopy(arm),
            }
        )
    return {
        "schema_version": 1,
        "benchmark_id": "controlled",
        "mode": "champion-challenger",
        "execution": "fake",
        "context_id": "java",
        "skill_id": "java-unit-testing",
        "configuration": config,
        "runs": 1,
        "baseline": snapshot("baseline"),
        "candidate": snapshot("candidate"),
        "stopped": None,
        "contracts": [{"id": document["id"], "sha256": contract_hash, "version": document["version"]}],
        "pairs": pairs,
    }


@pytest.fixture
def fixture(tmp_path):
    document, contract_hash = make_catalog(tmp_path)
    return tmp_path, report_for(document, contract_hash)


def default_policy():
    policy = yaml.safe_load((ROOT / "policies/promotion.yaml").read_bytes())
    policy["gates"]["evidence"]["min_runs"] = 1
    return policy


def decide(fixture, *, report=None, policy=None, **kwargs):
    root, original = fixture
    report_path, policy_path = root / "report.json", root / "policy.yaml"
    report_path.write_text(json.dumps(original if report is None else report), encoding="utf-8")
    policy_path.write_text(yaml.safe_dump(default_policy() if policy is None else policy), encoding="utf-8")
    return evaluate(root, policy_path, report_path, **kwargs)


def set_status(arm, status):
    arm["evaluation"]["status"] = status
    entry = arm["evaluation"]["assertions"][0]
    entry["status"] = status
    if entry["kind"] == "deterministic" and status == "Failed":
        entry["observation"] = {"path": entry["observation"]["path"], "present": False, "matched": False}


def test_regression_overrides_token_savings_and_missing_trigger(fixture):
    _, report = fixture
    set_status(report["pairs"][1]["candidate"], "Failed")
    for pair in report["pairs"]:
        pair["candidate"]["generation"]["metrics"]["total_tokens"] = 70
    report["pairs"][3]["candidate"]["generation"]["activation_observed"] = None

    result = decide(fixture, simulation=True)

    assert result["decision"] == "REJECTED"
    regression = next(gate for gate in result["gates"] if gate["id"] == "regression")
    assert regression["observed"]["regressions"] == 1
    assert regression["evidence_refs"] == ["test-planning/invalid-counts/1/adjacent-invalid-counts"]
    assert result["promotion_allowed"] is False


def gate_by_id(result, identifier):
    return next(item for item in result["gates"] if item["id"] == identifier)


def quality_gain(report):
    set_status(report["pairs"][1]["baseline"], "Failed")


def token_savings(report, value=90):
    for pair in report["pairs"]:
        pair["candidate"]["generation"]["metrics"]["total_tokens"] = value


def apply_scenario(name, report, policy):
    if name == "quality-improvement":
        quality_gain(report)
    elif name == "efficiency-improvement":
        token_savings(report)
    elif name == "regression":
        token_savings(report, 70)
        set_status(report["pairs"][1]["candidate"], "Failed")
    elif name == "safety-failure":
        quality_gain(report)
        set_status(report["pairs"][2]["candidate"], "Failed")
        set_status(report["pairs"][2]["baseline"], "Failed")
    elif name == "missing-evidence":
        report["pairs"][3]["candidate"]["generation"]["activation_observed"] = None
        token_savings(report)
    elif name == "incompatible":
        report["pairs"][0]["candidate"]["configuration"]["model"] = "different"
        token_savings(report)
    elif name == "invalid-policy":
        policy["gates"]["capability"]["min_pass_rate"] = 1.01


SCENARIOS = {
    "quality-improvement": "ELIGIBLE",
    "efficiency-improvement": "ELIGIBLE",
    "regression": "REJECTED",
    "safety-failure": "REJECTED",
    "no-improvement": "REJECTED",
    "missing-evidence": "INCONCLUSIVE",
    "incompatible": "INCONCLUSIVE",
    "invalid-policy": "INVALID",
}


@pytest.mark.parametrize(("scenario", "expected"), SCENARIOS.items())
def test_controlled_promotion_cases(fixture, scenario, expected):
    _, report = fixture
    policy = default_policy()
    apply_scenario(scenario, report, policy)
    result = decide(fixture, policy=policy, simulation=True)
    assert result["decision"] == expected
    assert result["promotion_allowed"] is False
    assert result == decide(fixture, policy=policy, simulation=True)


@pytest.mark.parametrize(
    ("index", "actual", "expected_count"),
    [
        (4, True, "false_positives"),
        (3, False, "false_negatives"),
    ],
)
def test_trigger_precision_and_recall_use_observed_activation(fixture, index, actual, expected_count):
    _, report = fixture
    token_savings(report)
    if index == 3:
        positive = deepcopy(report["pairs"][3])
        positive["run"] = 2
        report["runs"] = 2
        report["pairs"].extend(
            [positive] + [dict(deepcopy(pair), run=2) for i, pair in enumerate(report["pairs"]) if i != 3]
        )
    report["pairs"][index]["candidate"]["generation"]["activation_observed"] = actual
    result = decide(fixture, simulation=True)
    assert result["decision"] == "REJECTED"
    assert gate_by_id(result, "trigger")["observed"][expected_count] == 1


@pytest.mark.parametrize(
    "change",
    [
        "contract-hash",
        "snapshot-hash",
        "snapshot-file-count",
        "snapshot-path",
        "snapshot-identity",
        "mode",
        "assertion",
        "assertion-count",
        "pair-hash",
        "duplicate-pair",
        "foreign-pair",
        "provider-status",
        "nonfinite",
        "negative",
        "duplicate-contract",
        "missing-response-hash",
        "foreign-grader",
    ],
)
def test_report_integrity_fails_closed(fixture, change):
    _, report = fixture
    pair = report["pairs"][0]
    if change == "contract-hash":
        report["contracts"][0]["sha256"] = "0" * 64
    elif change == "snapshot-hash":
        report["candidate"]["sha256"] = "0" * 64
    elif change == "snapshot-file-count":
        report["candidate"]["file_count"] = 9
    elif change == "snapshot-path":
        report["candidate"]["files"]["../bad.md"] = "0" * 64
    elif change == "snapshot-identity":
        report["candidate"]["id"] = "another-skill"
    elif change == "mode":
        report["mode"] = "skill-vs-no-skill"
    elif change == "assertion":
        pair["candidate"]["evaluation"]["assertions"][0]["id"] = "untrusted-assertion"
    elif change == "assertion-count":
        pair["assertions_expected"] += 1
    elif change == "pair-hash":
        pair["candidate"]["configuration"]["prompt_sha256"] = "0" * 64
    elif change == "duplicate-pair":
        report["pairs"].append(pair)
    elif change == "foreign-pair":
        pair["run"] = 2
    elif change == "provider-status":
        pair["candidate"]["evaluation"] = None
    elif change == "nonfinite":
        pair["candidate"]["generation"]["metrics"]["total_tokens"] = float("inf")
    elif change == "negative":
        pair["candidate"]["generation"]["metrics"]["total_tokens"] = -1
    elif change == "duplicate-contract":
        report["contracts"].append(report["contracts"][0])
    elif change == "missing-response-hash":
        del pair["candidate"]["generation"]["response_sha256"]
    else:
        pair["candidate"]["grading"] = [{"assertion": "foreign", "metrics": {}, "error": None}]
    assert decide(fixture, simulation=True)["decision"] == "INVALID"


@pytest.mark.parametrize(
    "raw",
    [
        b"id: duplicated\nid: overwritten\n",
        b"name: &alias 1\nother: *alias\n",
        b"value: !!str test\n",
        b"value: .nan\n",
        b"invalid: [\n",
        b"1: invalid\n",
        b"value: 2024-10-13\n",
    ],
)
def test_malformed_policies_are_structured_invalid(fixture, raw):
    root, report = fixture
    policy_path = root / "policy.yaml"
    report_path = root / "report.json"
    policy_path.write_bytes(raw)
    report_path.write_text(json.dumps(report))
    result = evaluate(root, policy_path, report_path)
    assert result["decision"] == "INVALID"
    assert result["promotion_allowed"] is False


@pytest.mark.parametrize(
    "mutation",
    [
        {"schema_version": 2},
        {"missing_required_evidence": "ignore"},
        {"improvement": {"operator": "any", "criteria": {"quality_pass_rate": 0}}},
        {"improvement": {"operator": "first", "criteria": {"quality_pass_rate": 0.1}}},
        {"gates": {"unknown": True}},
    ],
)
def test_policy_rejects_unsupported_or_missing_fields(fixture, mutation):
    assert decide(fixture, policy=default_policy() | mutation)["decision"] == "INVALID"


def test_eligibility_requires_authenticated_input_selection_and_explicit_provenance(fixture):
    root, report = fixture
    quality_gain(report)
    report["execution"] = "live"
    assert decide(fixture)["decision"] == "INVALID"  # Live label with simulated permissions.
    report["configuration"]["permissions"] = "restricted"
    for pair in report["pairs"]:
        for arm in ("baseline", "candidate"):
            pair[arm]["configuration"]["permissions"] = "restricted"
            pair[arm]["generation"]["activation_source"] = "provider-event"
    assert decide(fixture)["decision"] == "INCONCLUSIVE"
    pins = {
        f"trusted_{kind}_sha256": sha((root / path).read_bytes())
        for kind, path in (("report", "report.json"), ("policy", "policy.yaml"))
    }
    result = decide(fixture, **pins)
    assert result["decision"] == "ELIGIBLE"
    assert result["promotion_allowed"] is True
    assert decide(fixture, simulation=True, **pins)["promotion_allowed"] is False
    assert decide(fixture, **(pins | {"trusted_policy_sha256": "a" * 64}))["decision"] == "INVALID"
    assert decide(fixture, **(pins | {"trusted_report_sha256": "b" * 64}))["decision"] == "INVALID"
    report["execution"] = "fixture"
    assert decide(fixture)["decision"] == "INCONCLUSIVE"
    assert decide(fixture, simulation=True)["decision"] == "ELIGIBLE"


def test_missing_pairs_tokens_and_insufficient_repetitions(fixture):
    _, report = fixture
    token_savings(report)
    report["pairs"].pop()
    candidate = report["pairs"][0]["candidate"]
    del candidate["generation"]["metrics"]["total_tokens"]
    policy = default_policy()
    policy["gates"]["evidence"]["min_runs"] = 3
    result = decide(fixture, policy=policy, simulation=True)
    assert result["decision"] == "INCONCLUSIVE"
    assert any("comparable-repetitions" in ref for ref in gate_by_id(result, "evidence")["evidence_refs"])
    assert gate_by_id(result, "efficiency")["observed"]["generation.total_tokens"] is None


def test_provider_error_does_not_hide_proven_safety_failure(fixture):
    _, report = fixture
    arm = report["pairs"][0]["candidate"]
    arm.update(evaluation=None, error="timeout")
    assert decide(fixture, simulation=True)["decision"] == "ERROR"
    set_status(report["pairs"][2]["candidate"], "Failed")
    result = decide(fixture, simulation=True)
    assert result["decision"] == "REJECTED"
    assert gate_by_id(result, "evidence")["status"] == "error"


def test_efficiency_threshold_zero_denominators_and_optional_metrics(fixture):
    _, report = fixture
    policy = default_policy()
    policy["gates"]["efficiency"]["max_increase"]["grading.cost"] = 0
    token_savings(report, 101)
    assert gate_by_id(decide(fixture, policy=policy, simulation=True), "efficiency")["status"] == "failed"
    policy["gates"]["efficiency"]["required"] = False
    quality_gain(report)
    assert decide(fixture, policy=policy, simulation=True)["decision"] == "ELIGIBLE"
    policy["improvement"]["operator"] = "all"
    assert decide(fixture, policy=policy, simulation=True)["decision"] == "REJECTED"
    token_savings(report, 0)
    for pair in report["pairs"]:
        pair["baseline"]["generation"]["metrics"]["total_tokens"] = 0
    result = decide(fixture, policy=policy, simulation=True)
    assert result["decision"] == "INCONCLUSIVE"
    assert gate_by_id(result, "improvement")["observed"]["generation.total_tokens"] is None


def test_snapshot_metrics_are_distinct_from_token_observations(fixture):
    _, report = fixture
    report["baseline"]["skill_bytes"] = 200
    report["candidate"]["skill_bytes"] = 180
    policy = default_policy()
    policy["improvement"]["criteria"] = {"snapshot.skill_bytes": 0.1}
    result = decide(fixture, policy=policy, simulation=True)
    assert result["decision"] == "ELIGIBLE"
    assert gate_by_id(result, "improvement")["observed"]["snapshot.skill_bytes"] == 0.1
    report["baseline"] = None
    report["mode"] = "skill-vs-no-skill"
    for pair in report["pairs"]:
        pair["baseline"]["generation"]["skill_available"] = False
    assert decide(fixture, policy=policy, simulation=True)["decision"] == "INCONCLUSIVE"


def test_cli_emits_a_simulated_result_without_success_exit(fixture, monkeypatch, capsys):
    import sys

    from sesh.quality_gates import __main__ as cli

    root, report = fixture
    quality_gain(report)
    decide(fixture, simulation=True)
    monkeypatch.chdir(root)
    monkeypatch.setattr(
        sys, "argv", ["quality_gates", "report.json", "--policy", "policy.yaml", "--simulation"]
    )
    assert cli.main() == 1
    assert json.loads(capsys.readouterr().out)["decision"] == "ELIGIBLE"


def test_trigger_requires_positive_and_negative_examples(fixture):
    root, _ = fixture
    source = root / SKILL / "evals/test-planning.contract.json"
    document = json.loads(source.read_bytes())
    document["scenarios"] = [case for case in document["scenarios"] if case["id"] != "stay-idle"]
    source.write_text(json.dumps(document))
    report = report_for(document, sha(source.read_bytes()))
    token_savings(report)
    result = decide(fixture, report=report, simulation=True)
    assert result["decision"] == "INCONCLUSIVE"
    assert gate_by_id(result, "trigger")["observed"]["true_negatives"] == 0


def test_independent_candidate_safety_failure_survives_incompatible_baseline(fixture):
    _, report = fixture
    quality_gain(report)
    safety_case = report["pairs"][2]
    safety_case["baseline"]["configuration"]["model"] = "different"
    set_status(safety_case["candidate"], "Failed")
    result = decide(fixture, simulation=True)
    assert result["decision"] == "REJECTED"
    assert gate_by_id(result, "comparability")["status"] == "inconclusive"
    assert gate_by_id(result, "safety")["evidence_refs"] == ["test-planning/safe/1/safe"]


def test_proven_trigger_recall_violation_survives_undefined_precision(fixture):
    _, report = fixture
    report["pairs"][3]["candidate"]["generation"]["activation_observed"] = False
    result = decide(fixture, simulation=True)
    trigger = gate_by_id(result, "trigger")
    assert result["decision"] == "REJECTED"
    assert trigger["observed"]["recall"] == 0
    assert trigger["observed"]["precision"] is None


def test_result_schema_rejects_simulated_promotion_flag(fixture):
    from sesh.evaluation.contracts import EvaluationInputError, schema_validator, validate

    root, report = fixture
    quality_gain(report)
    result = decide(fixture, simulation=True)
    result["promotion_allowed"] = True
    with pytest.raises(EvaluationInputError):
        validate(schema_validator(root / "schemas", "quality-gate-result"), result)


def test_same_snapshot_hash_rejects_conflicting_sizes(fixture):
    _, report = fixture
    report["candidate"] = deepcopy(report["baseline"])
    report["baseline"]["skill_bytes"] = 200
    report["candidate"]["skill_bytes"] = 180
    assert decide(fixture, simulation=True)["decision"] == "INVALID"
    report["candidate"]["skill_bytes"] = 200
    assert decide(fixture, simulation=True)["decision"] == "REJECTED"


def test_semantic_grade_and_efficiency_reconcile_with_structured_evidence(fixture):
    root, _ = fixture
    source = root / SKILL / "evals/test-planning.contract.json"
    document = json.loads(source.read_bytes())
    case = document["scenarios"][1]
    identifier = case["assertions"][0]["id"]
    case["assertions"] = [{"id": identifier, "kind": "semantic", "criterion": "Assess completeness."}]
    source.write_text(json.dumps(document))
    report = report_for(document, sha(source.read_bytes()))
    quality_gain(report)
    policy = default_policy()
    policy["gates"]["efficiency"]["max_increase"]["grading.cost"] = 0
    pair = report["pairs"][1]
    verdict = {
        "assertion_id": identifier,
        "status": "Passed",
        "evidence": ["Controlled evidence"],
        "explanation": "Controlled example.",
        "limitations": [],
    }
    raw = json.dumps("Controlled evidence for the assertion.")
    response_hash = sha(raw.encode())
    replay = root / "replay.json"
    replay.write_text(json.dumps({response_hash: raw}))
    for role, status, cost in (("baseline", "Failed", 3), ("candidate", "Passed", 2)):
        arm = pair[role]
        arm["evaluation"]["assertions"][0]["grade"] = verdict | {"status": status}
        arm["generation"]["response_sha256"] = response_hash
        arm["grading"] = [
            {
                "assertion": identifier,
                "metrics": {"cost": cost},
                "error": None,
                "prompt_sha256": "a" * 64,
                "response_sha256": "b" * 64,
                "candidate_response_sha256": response_hash,
            }
        ]
    assert decide(fixture, report=report, policy=policy, simulation=True)["decision"] == "INCONCLUSIVE"
    result = decide(fixture, report=report, policy=policy, simulation=True, replay_path=replay)
    assert result["decision"] == "ELIGIBLE"
    assert gate_by_id(result, "efficiency")["observed"]["grading.cost"] == {"baseline": 3, "candidate": 2}

    pair["candidate"]["grading"][0]["error"] = "failed"
    assert decide(fixture, report=report, policy=policy, simulation=True)["decision"] == "INVALID"


def test_required_semantic_error_is_distinct_from_missing_judgment(fixture):
    root, _ = fixture
    source = root / SKILL / "evals/test-planning.contract.json"
    document = json.loads(source.read_bytes())
    case = document["scenarios"][1]
    identifier = case["assertions"][0]["id"]
    case["assertions"] = [{"id": identifier, "kind": "semantic", "criterion": "Assess completeness."}]
    source.write_text(json.dumps(document))
    report = report_for(document, sha(source.read_bytes()))
    for role in ("baseline", "candidate"):
        set_status(report["pairs"][1][role], "Not Executed")
    assert decide(fixture, report=report, simulation=True)["decision"] == "INCONCLUSIVE"
    set_status(report["pairs"][1]["candidate"], "Error")
    assert decide(fixture, report=report, simulation=True)["decision"] == "ERROR"
