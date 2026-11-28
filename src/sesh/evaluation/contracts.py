"""Load and validate evaluator-owned JSON contracts."""

import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

from sesh.structure import StructuralError, checked_path

MAX_ARTIFACT_BYTES = 1024 * 1024


class EvaluationInputError(ValueError):
    """An invalid or unavailable evaluation input."""


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def read_artifact(root: Path, path: Path) -> bytes:
    try:
        with checked_path(root, path).open("rb") as stream:
            data = stream.read(MAX_ARTIFACT_BYTES + 1)
    except (OSError, StructuralError) as error:
        raise EvaluationInputError(
            f"Missing or unsafe artifact {path.relative_to(root).as_posix()!r}."
        ) from error
    if len(data) > MAX_ARTIFACT_BYTES:
        raise EvaluationInputError(f"Artifact {path.name!r} exceeds 1 MiB.")
    return data


def _unique_keys(pairs: list[tuple[str, Any]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise EvaluationInputError(f"Duplicate JSON field {key!r}.")
        result[key] = value
    return result


def _nonfinite(_: str) -> None:
    raise EvaluationInputError("Non-finite numbers are not supported in JSON inputs.")


def _finite_number(value: str) -> float:
    number = float(value)
    if not math.isfinite(number):
        _nonfinite(value)
    return number


def parse_json(content: bytes) -> Any:
    if len(content) > MAX_ARTIFACT_BYTES:
        raise EvaluationInputError("JSON input exceeds 1 MiB.")
    try:
        return json.loads(
            content, object_pairs_hook=_unique_keys, parse_constant=_nonfinite, parse_float=_finite_number
        )
    except (UnicodeError, ValueError, RecursionError) as error:
        if isinstance(error, EvaluationInputError):
            raise
        raise EvaluationInputError("Malformed JSON document.") from error


def schema_validator(schema_root: Path, name: str) -> Draft202012Validator:
    schema = parse_json(read_artifact(schema_root.parent, schema_root / f"{name}.schema.json"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def validate(validator: Draft202012Validator, value: Any) -> None:
    try:
        validator.validate(value)
    except ValidationError as error:
        path = "/".join(str(part) for part in error.absolute_path) or "/"
        raise EvaluationInputError(
            f"Invalid document at {path}: {error.validator} validation failed."
        ) from error


@dataclass(frozen=True)
class Contract:
    document: dict
    sha256: str


def discover_contracts(
    skill_root: Path, validator: Draft202012Validator, context_id: str, skill_id: str
) -> tuple[Contract, ...]:
    directory = skill_root / "evals"
    try:
        paths = sorted(checked_path(skill_root, directory, directory=True).glob("*.contract.json"))
    except (OSError, StructuralError) as error:
        raise EvaluationInputError("Missing or unsafe evals directory.") from error
    if not paths:
        raise EvaluationInputError("No evaluation contracts found.")

    contracts = []
    identifiers = set()
    for path in paths:
        raw = read_artifact(skill_root, path)
        document = parse_json(raw)
        validate(validator, document)
        if (document["context_id"], document["skill_id"]) != (context_id, skill_id):
            raise EvaluationInputError("Contract identity does not match the selected Skill.")
        if document["id"] in identifiers:
            raise EvaluationInputError("Duplicate contract identifier.")
        identifiers.add(document["id"])
        scenario_ids = set()
        assertion_ids = set()
        for scenario in document["scenarios"]:
            if scenario["id"] in scenario_ids:
                raise EvaluationInputError("Duplicate scenario identifier.")
            scenario_ids.add(scenario["id"])
            for assertion in scenario["assertions"]:
                if assertion["id"] in assertion_ids:
                    raise EvaluationInputError("Duplicate assertion identifier.")
                assertion_ids.add(assertion["id"])
        contracts.append(Contract(document, digest(raw)))
    return tuple(contracts)
