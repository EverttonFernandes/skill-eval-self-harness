"""Compose and validate independent grading requests."""

import json
import tempfile
from pathlib import Path
from string import Template

from sesh.evaluation.contracts import EvaluationInputError, digest, parse_json, validate
from sesh.providers import AgentProvider, AgentRequest


def grading_prompt(
    instructions: str, template: str, scenario: dict, assertion: dict, response: object
) -> str:
    payload = {
        "task": scenario["prompt"],
        "expected_behavior": scenario["expected_behavior"],
        "assertion": {"id": assertion["id"], "criterion": assertion["criterion"]},
        "candidate_output": response,
        "authorized_evidence": [],
    }
    return (
        instructions
        + "\n\n"
        + Template(template).substitute(grading_input=json.dumps(payload, sort_keys=True))
    )


def grade(
    provider: AgentProvider,
    model: str,
    timeout: int,
    instructions: str,
    template: str,
    schema,
    scenario: dict,
    assertion: dict,
    response: object,
) -> tuple[dict, dict]:
    prompt = grading_prompt(instructions, template, scenario, assertion, response)
    with tempfile.TemporaryDirectory(prefix="sesh-grading-") as directory:
        workspace = Path(directory)
        output_schema = workspace / "grading-result.schema.json"
        # The provider schema uses the strict object subset. The evaluator independently enforces size limits.
        output_schema.write_text(
            json.dumps(
                {
                    "type": "object",
                    "additionalProperties": False,
                    "required": list(schema.schema["required"]),
                    "properties": {
                        "assertion_id": {"type": "string"},
                        "status": {"type": "string", "enum": ["Passed", "Failed", "Inconclusive"]},
                        "evidence": {"type": "array", "items": {"type": "string"}},
                        "explanation": {"type": "string"},
                        "limitations": {"type": "array", "items": {"type": "string"}},
                    },
                }
            ),
            encoding="utf-8",
        )
        result = provider.run(AgentRequest(prompt, model, workspace, timeout, output_schema))
    evidence = {
        "assertion": assertion["id"],
        "metrics": result.metrics,
        "events": result.events,
        "error": result.error,
        "prompt_sha256": digest(prompt.encode()),
    }
    entry = {"id": assertion["id"], "kind": "semantic"}
    if result.error or result.response is None:
        evidence["error"] = result.error or "missing-grade"
        return {**entry, "status": "Error", "diagnostic": evidence["error"]}, evidence
    evidence["response_sha256"] = digest(result.response.encode())
    try:
        verdict = parse_json(result.response.encode())
        validate(schema, verdict)
        if verdict["assertion_id"] != assertion["id"]:
            raise EvaluationInputError("Grading assertion identifier mismatch.")
    except EvaluationInputError:
        evidence["error"] = "invalid-grade"
        return {**entry, "status": "Error", "diagnostic": "invalid-grade"}, evidence
    # Keep the grader's rationale in the local, ignored report, where it remains reviewable.
    return {**entry, "status": verdict["status"], "grade": verdict}, evidence
