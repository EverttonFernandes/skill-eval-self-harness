"""Execute paired Skill experiments and generate structured evidence."""

import json
import tempfile
from collections.abc import Callable
from contextlib import nullcontext
from datetime import datetime, timezone
from pathlib import Path
from string import Template
from typing import Any
from uuid import uuid4

from sesh.evaluation.contracts import (
    EvaluationInputError,
    digest,
    discover_contracts,
    parse_json,
    read_artifact,
    schema_validator,
)
from sesh.evaluation.runner import evaluate_scenario
from sesh.providers import AgentProvider, AgentRequest

from .comparison import aggregate, compare
from .grading import grade
from .replay import reserve_replay, write_replay
from .trace import LocalTrace
from .workspace import Snapshot, resolve_skill, snapshot


def benchmark(
    root: Path,
    provider: AgentProvider,
    context: str,
    skill_id: str,
    *,
    model: str,
    grader_model: str,
    mode: str = "skill-vs-no-skill",
    champion_catalog: Path | None = None,
    candidate_catalog: Path | None = None,
    replay_path: Path | None = None,
    runs: int = 1,
    timeout: int = 90,
    max_provider: int | None = None,
    max_grader: int = 2,
    live_authorized: bool = False,
    smoke_scenarios: list[str] | None = None,
    trace_fixture: Callable[[str, LocalTrace], None] | None = None,
) -> dict:
    """Run both arms using a frozen contract set and a bounded, no-retry schedule."""
    if trace_fixture is not None and provider.live:
        raise EvaluationInputError("Local trace fixtures require an offline provider.")
    if max_provider is None:
        max_provider = 6 if provider.live else 12
    if provider.live and not live_authorized:
        raise EvaluationInputError("Explicit live execution authorization is required.")
    if not model.strip() or not grader_model.strip():
        raise EvaluationInputError("Generation and grader models must be explicit.")
    if not 1 <= runs <= 20 or not 1 <= timeout <= 600 or max_provider < 0 or max_grader < 0:
        raise EvaluationInputError("Invalid execution limits.")
    if mode not in ("skill-vs-no-skill", "champion-challenger"):
        raise EvaluationInputError("Unsupported benchmark mode.")
    if (mode == "champion-challenger") != (champion_catalog is not None):
        raise EvaluationInputError("Champion/Challenger requires an explicit reference catalog.")

    root = root.absolute()
    skill = resolve_skill(root / "contexts", context, skill_id)
    candidate = snapshot(resolve_skill(candidate_catalog, context, skill_id) if candidate_catalog else skill)
    baseline = snapshot(resolve_skill(champion_catalog, context, skill_id)) if champion_catalog else None
    schemas = root / "schemas"
    contracts = discover_contracts(
        skill.path, schema_validator(schemas, "evaluation-contract"), context, skill_id
    )
    cases = [(contract, case) for contract in contracts for case in contract.document["scenarios"]]
    if smoke_scenarios is not None:
        selected = set(smoke_scenarios)
        cases = [(contract, case) for contract, case in cases if case["id"] in selected]
        if (
            len(smoke_scenarios) != 3
            or len(cases) != 3
            or {case["id"] for _, case in cases} != selected
            or len(selected) != 3
        ):
            raise EvaluationInputError("Smoke requires three distinct, unambiguous scenario IDs.")
        if runs != 1 or timeout > 90:
            raise EvaluationInputError("Smoke requires one run and a timeout of at most 90 seconds.")
        max_provider = min(max_provider, 6)
        max_grader = min(max_grader, 2)
    generations = 2 * runs * len(cases)
    grades = 2 * runs * sum(row["kind"] == "semantic" for _, case in cases for row in case["assertions"])
    if generations > max_provider or grades > max_grader:
        raise EvaluationInputError(
            f"Execution budget exceeded: {generations} generation and up to {grades} grading calls."
        )

    grader_schema = schema_validator(schemas, "grading-result")
    grader_instructions = read_artifact(root, root / "agents/grader.md").decode()
    grader_template = read_artifact(root, root / "prompts/grading.md").decode()
    task_template = read_artifact(root, root / "prompts/benchmark-task.md").decode()
    configuration = {
        "provider": provider.identity,
        "provider_version": provider.version,
        "model": model,
        "grader_model": grader_model,
        "timeout_seconds": timeout,
        "task_template_sha256": digest(task_template.encode()),
        "grader_template_sha256": digest(grader_template.encode()),
        "grader_instructions_sha256": digest(grader_instructions.encode()),
        "grader_schema_sha256": digest(json.dumps(grader_schema.schema, sort_keys=True).encode()),
        "task_transport": "markdown-prompt-with-json-response",
        "activation_mode": "implicit",
        "permissions": "restricted-read-only-no-tool-network" if provider.live else "simulated",
    }
    started = datetime.now(timezone.utc)
    pairs = []
    calls = {"generation": 0, "grading": 0}
    stopped = None
    replay: dict[str, str] = {}

    def execute(case: dict, available: Snapshot | None, config: dict) -> dict:
        nonlocal stopped
        prompt = Template(task_template).substitute(task=case["prompt"])
        with tempfile.TemporaryDirectory(prefix="sesh-benchmark-") as directory:
            workspace = Path(directory)
            trace = None
            if available:
                available.materialize(workspace)
                if trace_fixture is not None:
                    trace = LocalTrace(workspace, available)
                    trace_fixture(case["id"], trace)
            calls["generation"] += 1
            output = provider.run(AgentRequest(prompt, model, workspace, timeout))
        generation = {
            "metrics": output.metrics,
            "events": output.events,
            "skill_available": available is not None,
            "activation_observed": output.activation.observed if output.activation else None,
            "activation_source": output.activation.source if output.activation else None,
            "reference_load_observed": output.reference_load.observed if output.reference_load else None,
            "reference_load_source": output.reference_load.source if output.reference_load else None,
        }
        if trace and not output.error:
            generation.update(trace.observations())
        record: dict[str, Any] = {
            "configuration": config,
            "generation": generation,
            "grading": [],
            "error": output.error,
            "evaluation": None,
        }
        if output.error:
            stopped = output.error
            return record
        if output.response is None:
            record["error"] = "missing-response"
            return record
        try:
            response_bytes = output.response.encode()
            response = parse_json(response_bytes)
        except (EvaluationInputError, UnicodeEncodeError):
            record["error"] = "invalid-response-json"
            return record
        response_hash = digest(response_bytes)
        generation["response_sha256"] = response_hash
        if replay_path is not None:
            replay[response_hash] = output.response

        def semantic(assertion: dict) -> dict:
            nonlocal stopped
            if stopped:
                return {
                    "id": assertion["id"],
                    "kind": "semantic",
                    "status": "Not Executed",
                    "diagnostic": "Benchmark stopped after a provider error.",
                }
            calls["grading"] += 1
            assertion_result, evidence = grade(
                provider,
                grader_model,
                timeout,
                grader_instructions,
                grader_template,
                grader_schema,
                case,
                assertion,
                response,
                candidate_response_sha256=response_hash,
            )
            record["grading"].append(evidence)
            if evidence["error"] not in (None, "invalid-grade"):
                stopped = evidence["error"]
            return assertion_result

        record["evaluation"] = evaluate_scenario(case, response, grade=semantic)
        return record

    replay_output = reserve_replay(replay_path) if replay_path is not None else nullcontext()
    with replay_output as stream:
        for run in range(1, runs + 1):
            for case_index, (contract, case) in enumerate(cases):
                order = (
                    ("baseline", "candidate")
                    if (run - 1 + case_index) % 2 == 0
                    else ("candidate", "baseline")
                )
                keys = {
                    **configuration,
                    "contract_sha256": contract.sha256,
                    "prompt_sha256": digest(case["prompt"].encode()),
                }
                pair = {
                    "run": run,
                    "contract": contract.document["id"],
                    "scenario": case["id"],
                    "order": order,
                    "assertions_expected": len(case["assertions"]),
                    "grading_expected": sum(row["kind"] == "semantic" for row in case["assertions"]),
                    "baseline": None,
                    "candidate": None,
                }
                for arm in order:
                    if not stopped:
                        pair[arm] = execute(case, baseline if arm == "baseline" else candidate, keys.copy())
                pairs.append(pair)
        if stream is not None:
            write_replay(stream, replay)
    return {
        "schema_version": 1,
        "benchmark_id": str(uuid4()),
        "mode": mode,
        "execution": "live" if provider.live else "fake",
        "started_at": started.isoformat(),
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "context_id": context,
        "skill_id": skill_id,
        "configuration": configuration,
        "contracts": [
            {"id": item.document["id"], "version": item.document["version"], "sha256": item.sha256}
            for item in contracts
        ],
        "baseline": baseline.describe() if baseline else None,
        "candidate": candidate.describe(),
        "runs": runs,
        "limits": {"generation": max_provider, "grading": max_grader, "retries": 0},
        "calls": calls,
        "stopped": stopped,
        "pairs": pairs,
        "metrics": {arm: aggregate(pairs, arm) for arm in ("baseline", "candidate")},
        "comparison": compare(pairs),
        "limitations": [
            *(
                ["Partial smoke run. Evaluate completeness against the full contract."]
                if smoke_scenarios is not None
                else []
            ),
            "Skill activation and Reference loading are unknown unless supported telemetry was observed.",
            "Costs and financial caps are unavailable. Call limits do not bound provider-internal retries or tool turns.",
            "Generated code was not compiled or executed.",
            (
                "Results depend on the local Codex runtime and reviewed inputs. Admin/system Skills may remain active."
                if provider.live
                else "Fake provider responses do not establish real Skill behavior."
            ),
        ],
    }
