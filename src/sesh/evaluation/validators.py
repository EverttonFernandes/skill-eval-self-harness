"""Evaluate explicit predicates over JSON values."""

import json
from typing import Any

JSON_TYPES = {
    dict: "object",
    list: "array",
    str: "string",
    int: "number",
    float: "number",
    bool: "boolean",
    type(None): "null",
}


def _lookup(response: Any, path: list[str]) -> tuple[bool, Any]:
    for field in path:
        if not isinstance(response, dict) or field not in response:
            return False, None
        response = response[field]
    return True, response


def evaluate_assertion(assertion: dict, response: Any) -> dict:
    """Return an observation without copying response contents into evidence."""
    entry = {key: assertion[key] for key in ("id", "kind")}
    if assertion["kind"] == "semantic":
        return {**entry, "status": "Not Executed", "diagnostic": "No semantic grader is configured."}

    validator = assertion["validator"]
    present, value = _lookup(response, assertion["path"])
    observation = {"path": assertion["path"], "present": present}
    if present:
        observation["observed_type"] = JSON_TYPES[type(value)]

    entry.update(validator=validator, observation=observation)
    matched = present
    if present and validator == "field-type":
        matched = observation["observed_type"] == assertion["expected"]
    elif present and validator == "field-equals":
        try:
            # Canonical key order and explicit JSON types avoid Python's True == 1.
            matched = json.dumps(value, sort_keys=True) == json.dumps(assertion["expected"], sort_keys=True)
        except RecursionError:
            return {**entry, "status": "Error", "diagnostic": "The comparison exceeded the nesting limit."}
    observation["matched"] = matched
    return {**entry, "status": "Passed" if matched else "Failed"}
