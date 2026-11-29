"""Validate report identity and reconcile observations against trusted contracts."""

import json
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from jsonschema import Draft202012Validator

from sesh.benchmarking.comparison import DECISIVE, configurations_match
from sesh.benchmarking.workspace import resolve_skill
from sesh.evaluation.contracts import (
    EvaluationInputError,
    digest,
    discover_contracts,
)
from sesh.evaluation.runner import classify

from .observations import check_deterministic, check_grade, load_schema


@dataclass(frozen=True)
class Observation:
    ref: str
    category: str
    before: str | None
    after: str | None


@dataclass(frozen=True)
class Evidence:
    report: dict
    planned_pairs: int
    required: list[Observation]
    triggers: list[tuple[bool | None, bool | None]]
    good_pairs: list[dict]
    missing: list[str]
    incompatible: list[str]


def _check_snapshot(snapshot: dict, name: str) -> None:
    if snapshot["id"] != name:
        raise EvaluationInputError("Snapshot identity differs from the selected Skill.")
    files = snapshot["files"]
    for name in files:
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or "\\" in name or path.as_posix() != name:
            raise EvaluationInputError("Invalid Skill snapshot manifest path.")
    if snapshot["sha256"] != digest(json.dumps(files, sort_keys=True).encode()):
        raise EvaluationInputError("Skill snapshot manifest hash mismatch.")
    if "file_count" in snapshot and snapshot["file_count"] != len(files):
        raise EvaluationInputError("Skill snapshot file count mismatch.")


def inspect_report(root: Path, report: dict, minimum_runs: int, replay: dict[str, str]) -> Evidence:
    baseline, candidate = report["baseline"], report["candidate"]
    if (baseline is None) != (report["mode"] == "skill-vs-no-skill"):
        raise EvaluationInputError("Baseline snapshot does not match the benchmark mode.")
    for snapshot in [candidate] if baseline is None else [baseline, candidate]:
        _check_snapshot(snapshot, report["skill_id"])
    if (
        baseline
        and baseline["sha256"] == candidate["sha256"]
        and any(
            baseline[key] != candidate[key]
            for key in ("skill_bytes", "reference_bytes")
            if key in baseline and key in candidate
        )
    ):
        raise EvaluationInputError("Identical snapshots cannot have different content sizes.")
    skill = resolve_skill(root / "contexts", report["context_id"], report["skill_id"])
    contracts = discover_contracts(
        skill.path,
        load_schema(root / "schemas", "evaluation-contract"),
        report["context_id"],
        skill.name,
    )
    trusted = {item.document["id"]: (item.sha256, item.document["version"]) for item in contracts}
    observed = {item["id"]: (item["sha256"], item["version"]) for item in report["contracts"]}
    if len(observed) != len(report["contracts"]) or observed != trusted:
        raise EvaluationInputError("Benchmark contract identities do not match the trusted catalog.")

    scenarios = {
        (item.document["id"], case["id"]): case for item in contracts for case in item.document["scenarios"]
    }
    roster = {}
    for pair in report["pairs"]:
        key = (pair["contract"], pair["scenario"], pair["run"])
        if key in roster or key[:2] not in scenarios or key[2] > report["runs"]:
            raise EvaluationInputError("Benchmark has a duplicate or unexpected scenario repetition.")
        roster[key] = pair

    evidence = Evidence(report, len(scenarios) * report["runs"], [], [], [], [], [])
    grader_schema = load_schema(root / "schemas", "grading-result")
    for (contract, scenario), case in sorted(scenarios.items()):
        usable = 0
        for run in range(1, report["runs"] + 1):
            ref = f"{contract}/{scenario}/{run}"
            pair = roster.get((contract, scenario, run))
            left, right, compatible = _observations(
                report, pair, case, trusted[contract][0], grader_schema, replay
            )
            if not compatible:
                evidence.incompatible.append(ref)
            if (
                compatible
                and pair
                and all(
                    pair[arm] and pair[arm]["evaluation"] and not pair[arm]["error"]
                    for arm in ("baseline", "candidate")
                )
            ):
                usable += 1
                evidence.good_pairs.append(pair)
            if case["criticality"] != "required":
                continue
            for item in case["assertions"]:
                key = item["id"]
                observation = Observation(f"{ref}/{key}", case["category"], left.get(key), right.get(key))
                evidence.required.append(observation)
                if observation.before not in DECISIVE or observation.after not in DECISIVE:
                    evidence.missing.append(observation.ref)
            if case["category"] == "trigger":
                arm = pair["candidate"] if pair else None
                actual = _trigger_observation(arm, report["execution"]) if right and arm else None
                evidence.triggers.append((case.get("expected_activation"), actual))
        if case["criticality"] == "required" and usable < minimum_runs:
            evidence.missing.append(f"{contract}/{scenario}:comparable-repetitions")
    return evidence


def _observations(
    report: dict,
    pair: dict | None,
    case: dict,
    contract_hash: str,
    grader_schema: Draft202012Validator,
    replay: dict[str, str],
) -> tuple[dict, dict, bool]:
    if pair is None:
        return {}, {}, True
    expected = {item["id"]: item["kind"] for item in case["assertions"]}
    if pair["assertions_expected"] != len(expected) or pair["grading_expected"] != sum(
        kind == "semantic" for kind in expected.values()
    ):
        raise EvaluationInputError("Benchmark assertion counts differ from the trusted contract.")
    prompt_hash = digest(case["prompt"].encode())
    encoded_prompt_hash = digest(json.dumps(case["prompt"], ensure_ascii=True).encode("ascii"))
    shared_config = {
        **report["configuration"],
        "contract_sha256": contract_hash,
        "prompt_sha256": prompt_hash,
    }
    matched_configuration = True
    result: list[dict] = []
    left, right = pair["baseline"], pair["candidate"]
    for role, arm in (("baseline", left), ("candidate", right)):
        if arm is None:
            result.append({})
            continue
        if (
            arm["configuration"]["contract_sha256"] != contract_hash
            or arm["configuration"]["prompt_sha256"] != prompt_hash
        ):
            raise EvaluationInputError("Benchmark pair contract or prompt hash mismatch.")
        if arm["generation"]["skill_available"] != (report[role] is not None):
            raise EvaluationInputError("Skill availability differs from the benchmark mode.")
        matches = configurations_match(arm, {"configuration": shared_config})
        matched_configuration &= matches
        evaluation = arm["evaluation"]
        if (evaluation is None) != (arm["error"] is not None):
            raise EvaluationInputError("Benchmark evaluation contradicts the recorded execution status.")
        if evaluation is None:
            result.append({})
            continue
        observed = {item["id"]: item for item in evaluation["assertions"]}
        if (
            len(observed) != len(evaluation["assertions"])
            or {key: item["kind"] for key, item in observed.items()} != expected
            or (evaluation["id"], evaluation["category"], evaluation["criticality"])
            != (case["id"], case["category"], case["criticality"])
            or evaluation["prompt_sha256"] != encoded_prompt_hash
            or not arm["generation"].get("response_sha256")
        ):
            raise EvaluationInputError("Evaluation evidence differs from the trusted scenario definition.")
        statuses = {key: item["status"] for key, item in observed.items()}
        if evaluation["status"] != classify(list(statuses.values())):
            raise EvaluationInputError("Evaluation status disagrees with its assertion results.")
        verified = _verified_statuses(case, arm, observed, grader_schema, replay)
        result.append(verified if matches else {})
    return result[0], result[1], matched_configuration


def _trigger_observation(arm: dict, execution: str) -> bool | None:
    observation = arm["generation"]
    source = observation.get("activation_source")
    if execution == "live" and source != "provider-event":
        return None
    return observation["activation_observed"]


def _verified_statuses(
    case: dict, arm: dict, assertions: dict, schema: Draft202012Validator, replay: dict[str, str]
) -> dict:
    grading = arm["grading"]
    grades = {entry["assertion"]: entry for entry in grading}
    if len(grades) != len(grading) or any(
        assertions.get(key, {}).get("kind") != "semantic" for key in grades
    ):
        raise EvaluationInputError("Unexpected grading evidence.")
    statuses = {}
    for criterion in case["assertions"]:
        key = criterion["id"]
        row = assertions[key]
        status = row["status"]
        if criterion["kind"] == "deterministic" and status in DECISIVE:
            check_deterministic(criterion, row)
        if criterion["kind"] == "semantic" and status in DECISIVE | {"Inconclusive"}:
            status = check_grade(criterion, row, grades.get(key, {}), arm["generation"], schema, replay)
        statuses[key] = status
    return statuses
