"""Orchestrate deterministic evaluation using the existing Skill catalog."""

import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from sesh import scan_catalog

from .contracts import (
    EvaluationInputError,
    digest,
    discover_contracts,
    parse_json,
    read_artifact,
    schema_validator,
    validate,
)
from .validators import evaluate_assertion

STATUSES = ("Passed", "Failed", "Error", "Skipped", "Not Executed")
PRIORITY = ("Error", "Failed", "Not Executed", "Inconclusive", "Skipped", "Passed")


def classify(statuses: list[str]) -> str:
    """Prefer infrastructure errors and never approve incomplete required work."""
    return next((status for status in PRIORITY if status in statuses), "Not Executed")


def evaluate_scenario(scenario: dict, response: object, *, grade=None) -> dict:
    """Evaluate one scenario, optionally delegating semantic assertions."""
    assertions = [
        grade(assertion)
        if grade and assertion["kind"] == "semantic"
        else evaluate_assertion(assertion, response)
        for assertion in scenario["assertions"]
    ]
    prompt_bytes = json.dumps(scenario["prompt"], ensure_ascii=True).encode("ascii")
    return {
        **{key: scenario[key] for key in ("id", "category", "criticality")},
        "prompt_sha256": digest(prompt_bytes),
        "assertions": assertions,
        "status": classify([entry["status"] for entry in assertions]),
    }


def evaluate_skill(
    catalog_root: Path,
    schema_root: Path,
    context_id: str,
    skill_id: str,
    response_bundle: bytes,
    *,
    origin: str = "supplied",
) -> list[dict]:
    """Evaluate JSON responses as data, regardless of where they were produced."""
    if origin not in ("synthetic", "supplied"):
        raise EvaluationInputError("Unknown response origin.")
    catalog = scan_catalog(catalog_root)
    if not catalog.valid:
        diagnostic = catalog.diagnostics[0]
        raise EvaluationInputError(f"Invalid Skill catalog: {diagnostic.path!r} ({diagnostic.code}).")
    skill = next(
        (item for item in catalog.skills if (item.context_id, item.name) == (context_id, skill_id)), None
    )
    if skill is None:
        raise EvaluationInputError("Selected context and Skill were not found.")

    schema_root = schema_root.absolute()
    contracts = discover_contracts(
        skill.path, schema_validator(schema_root, "evaluation-contract"), context_id, skill_id
    )
    bundle = parse_json(response_bundle)
    validate(schema_validator(schema_root, "evaluation-responses"), bundle)
    linked = bundle["responses"]
    if set(linked) != {contract.document["id"] for contract in contracts}:
        raise EvaluationInputError("Response bundle must match the discovered contract identifiers.")
    for contract in contracts:
        document = contract.document
        if set(linked[document["id"]]) != {scenario["id"] for scenario in document["scenarios"]}:
            raise EvaluationInputError(f"Responses must match the scenarios in contract {document['id']!r}.")

    result_schema = schema_validator(schema_root, "evaluation-result")
    skill_hash = digest(read_artifact(skill.path, skill.path / "SKILL.md"))
    bundle_identity = {"id": bundle["id"], "sha256": digest(response_bundle), "origin": origin}
    results = []
    for contract in contracts:
        started_at = datetime.now(timezone.utc)
        start = time.monotonic()
        document = contract.document
        scenarios = [
            evaluate_scenario(scenario, linked[document["id"]][scenario["id"]])
            for scenario in document["scenarios"]
        ]
        summary = {status: sum(item["status"] == status for item in scenarios) for status in STATUSES}
        required = [item["status"] for item in scenarios if item["criticality"] == "required"]
        result = {
            "schema_version": 1,
            "run_id": str(uuid4()),
            "context_id": context_id,
            "skill_id": skill_id,
            "skill_sha256": skill_hash,
            "contract": {"id": document["id"], "version": document["version"], "sha256": contract.sha256},
            "response_bundle": bundle_identity.copy(),
            "environment": {"python": platform.python_version(), "platform": platform.system()},
            "started_at": started_at.isoformat(),
            "finished_at": datetime.now(timezone.utc).isoformat(),
            "duration_ms": int((time.monotonic() - start) * 1000),
            "status": classify(required),
            "summary": summary,
            "scenarios": scenarios,
        }
        validate(result_schema, result)
        results.append(result)
    return results
