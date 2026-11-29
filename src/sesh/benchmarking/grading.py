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


def check_grounding(verdict: dict, response: object) -> None:
    """Require decisive evidence to quote the supplied response."""
    if verdict["status"] == "Inconclusive":
        return
    text = response if isinstance(response, str) else json.dumps(response, sort_keys=True)
    if not verdict["evidence"] or any(
        not quote.strip() or quote not in text for quote in verdict["evidence"]
    ):
        raise EvaluationInputError("Decisive grading evidence must quote the supplied response.")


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
    *,
    candidate_response_sha256: str,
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
        "candidate_response_sha256": candidate_response_sha256,
    }
    entry = {"id": assertion["id"], "kind": "semantic"}
    if result.error or result.response is None:
        evidence["error"] = result.error or "missing-grade"
        return {**entry, "status": "Error", "diagnostic": evidence["error"]}, evidence
    try:
        raw = result.response.encode()
        evidence["response_sha256"] = digest(raw)
        verdict = parse_json(raw)
        validate(schema, verdict)
        if verdict["assertion_id"] != assertion["id"]:
            raise EvaluationInputError("Grading assertion identifier mismatch.")
        check_grounding(verdict, response)
    except (EvaluationInputError, UnicodeEncodeError):
        evidence["error"] = "invalid-grade"
        return {**entry, "status": "Error", "diagnostic": "invalid-grade"}, evidence
    # Keep the grader's rationale in the local, ignored report, where it remains reviewable.
    return {**entry, "status": verdict["status"], "grade": verdict}, evidence
