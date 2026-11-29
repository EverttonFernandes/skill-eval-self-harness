"""Evaluate promotion eligibility without executing providers or changing Skills."""

import json
from pathlib import Path

from sesh.benchmarking.replay import read_replay
from sesh.evaluation.contracts import (
    EvaluationInputError,
    digest,
    parse_json,
    read_artifact,
    validate,
)

from .evidence import inspect_report
from .gates import (
    capability,
    completeness,
    efficiency,
    gate,
    improvement,
    quality,
    regression,
    safety,
    trigger,
)
from .observations import GateEnvironmentError, load_schema
from .policy import load_policy


def _decision(results: list[dict]) -> str:
    required = {item["status"] for item in results if item["required"]}
    return next(
        (
            decision
            for status, decision in (
                ("invalid", "INVALID"),
                ("failed", "REJECTED"),
                ("error", "ERROR"),
                ("inconclusive", "INCONCLUSIVE"),
            )
            if status in required
        ),
        "ELIGIBLE",
    )


def evaluate(
    root: Path,
    policy_path: Path,
    report_path: Path,
    *,
    simulation: bool = False,
    replay_path: Path | None = None,
    trusted_policy_sha256: str | None = None,
    trusted_report_sha256: str | None = None,
) -> dict:
    """Evaluate report and policy bytes read from evaluator-selected paths."""
    root = root.absolute()
    schemas = root / "schemas"
    result_schema = None
    result: dict = {
        "schema_version": 1,
        "simulation": simulation,
        "evidence_type": "unknown",
        "policy": None,
        "benchmark": None,
    }
    results = []
    input_hashes: dict[str, str] = {}
    try:
        result_schema = load_schema(schemas, "quality-gate-result")
        policy_path = policy_path.absolute()
        report_path = report_path.absolute()
        policy_bytes = read_artifact(policy_path.parent, policy_path)
        report_bytes = read_artifact(report_path.parent, report_path)
        input_hashes = {"policy": digest(policy_bytes), "report": digest(report_bytes)}
        policy = load_policy(policy_bytes, load_schema(schemas, "promotion-policy"))
        result["policy"] = {
            "id": policy["id"],
            "version": policy["version"],
            "sha256": input_hashes["policy"],
        }
        report = parse_json(report_bytes)
        validate(load_schema(schemas, "quality-gate-benchmark"), report)
        evidence_type = report["execution"]
        live = evidence_type == "live"
        if live and (
            report["configuration"]["provider"] == "fake"
            or report["configuration"]["permissions"] == "simulated"
        ):
            raise EvaluationInputError("Live evidence has simulated provider configuration.")
        result.update(
            evidence_type=evidence_type,
            benchmark={
                "id": report["benchmark_id"],
                "sha256": input_hashes["report"],
                "context_id": report["context_id"],
                "skill_id": report["skill_id"],
                "mode": report["mode"],
                "baseline_sha256": report["baseline"]["sha256"] if report["baseline"] else None,
                "candidate_sha256": report["candidate"]["sha256"],
            },
        )
        for label, trusted in (("policy", trusted_policy_sha256), ("report", trusted_report_sha256)):
            if trusted is not None and trusted != input_hashes[label]:
                raise EvaluationInputError(f"Trusted {label} hash mismatch.")
        config = policy["gates"]
        replay = read_replay(replay_path) if replay_path is not None else {}
        evidence = inspect_report(root, report, config["evidence"]["min_runs"], replay)
        trusted_live = live and trusted_policy_sha256 is not None and trusted_report_sha256 is not None
        authorized = trusted_live or simulation
        results = [
            gate(
                "integrity",
                "passed",
                "REPORT_RECONCILED_WITH_TRUSTED_CONTRACTS",
                observed={
                    "policy_pin_verified": trusted_policy_sha256 is not None,
                    "report_pin_verified": trusted_report_sha256 is not None,
                },
            ),
            gate(
                "comparability",
                "inconclusive" if evidence.incompatible else "passed",
                "INCOMPATIBLE_OBSERVATIONS" if evidence.incompatible else "CONFIGURATIONS_MATCH",
                refs=evidence.incompatible,
            ),
            regression(evidence),
            safety(evidence),
        ]
        rates = quality(evidence)
        results.extend(
            (
                capability(rates, config["capability"]),
                trigger(evidence, config["trigger"]),
                efficiency(evidence, config["efficiency"]),
                completeness(evidence, config["evidence"], authorized=authorized),
                improvement(evidence, rates, policy["improvement"]),
            )
        )
    except EvaluationInputError as error:
        results = [gate("integrity", "invalid", "INVALID_INPUT", observed={"diagnostic": str(error)})]
    except GateEnvironmentError as error:
        results = [gate("integrity", "error", "SCHEMA_UNAVAILABLE", observed={"diagnostic": str(error)})]
    decision = _decision(results)
    decision_inputs = {"inputs": input_hashes, "simulation": simulation, "results": results}
    result.update(
        decision_id=digest(json.dumps(decision_inputs, sort_keys=True).encode()),
        decision=decision,
        promotion_allowed=(decision == "ELIGIBLE" and result["evidence_type"] == "live" and not simulation),
        gates=results,
    )
    if result_schema is not None:
        validate(result_schema, result)
    return result
