"""Verify the decisive observations emitted by the evaluation components."""

import re
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from sesh.benchmarking.grading import check_grounding
from sesh.evaluation.contracts import EvaluationInputError, parse_json, schema_validator, validate
from sesh.evaluation.validators import JSON_TYPES, value_digest

SHA256 = re.compile("[a-f0-9]{64}")


class GateEnvironmentError(RuntimeError):
    """An evaluator-owned resource is missing or unusable."""


def load_schema(root: Path, name: str) -> Draft202012Validator:
    try:
        return schema_validator(root, name)
    except (EvaluationInputError, SchemaError) as error:
        raise GateEnvironmentError(f"Evaluator schema is unavailable or invalid: {name}.") from error


def check_deterministic(assertion: dict, row: dict) -> None:
    obs = row.get("observation")
    kind = assertion["validator"]
    if (
        not isinstance(obs, dict)
        or row.get("validator") != kind
        or obs.get("path") != assertion["path"]
        or type(obs.get("present")) is not bool
        or type(obs.get("matched")) is not bool
    ):
        raise EvaluationInputError("Deterministic assertion lacks its required observation.")
    present = obs["present"]
    value_type = obs.get("observed_type")
    hash_value = obs.get("value_sha256")
    if present != (value_type in JSON_TYPES.values()) or ("observed_type" in obs and not present):
        raise EvaluationInputError("Deterministic observation presence and type disagree.")

    matched = present
    if present and kind == "field-type":
        matched = value_type == assertion["expected"]
    if present and kind == "field-equals":
        if not isinstance(hash_value, str) or SHA256.fullmatch(hash_value) is None:
            raise EvaluationInputError("Exact comparison lacks a value fingerprint.")
        matched = hash_value == value_digest(assertion["expected"])
        if matched and value_type != JSON_TYPES[type(assertion["expected"])]:
            raise EvaluationInputError("Exact comparison type contradicts the expected value.")
    elif "value_sha256" in obs:
        raise EvaluationInputError("Unexpected value fingerprint.")
    if obs["matched"] != matched or row["status"] != ("Passed" if matched else "Failed"):
        raise EvaluationInputError("Deterministic assertion status contradicts its observation.")


def check_grade(
    assertion: dict,
    row: dict,
    trace: dict,
    generation: dict,
    schema: Draft202012Validator,
    replay: dict[str, str],
) -> str:
    verdict = row.get("grade")
    if not isinstance(verdict, dict):
        raise EvaluationInputError("Semantic assertion lacks a structured verdict.")
    validate(schema, verdict)
    response_hash = generation["response_sha256"]
    if (
        verdict["assertion_id"] != assertion["id"]
        or verdict["status"] != row["status"]
        or trace.get("error") is not None
        or not trace.get("response_sha256")
        or not trace.get("prompt_sha256")
        or (row["status"] != "Inconclusive" and trace.get("candidate_response_sha256") != response_hash)
    ):
        raise EvaluationInputError("Semantic assertion lacks matching grader evidence.")
    if row["status"] == "Inconclusive":
        return "Inconclusive"
    if response_hash not in replay:
        return "Not Executed"
    check_grounding(verdict, parse_json(replay[response_hash].encode()))
    return row["status"]
