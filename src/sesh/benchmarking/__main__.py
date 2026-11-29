"""Run a controlled SESH benchmark and write JSON to stdout."""

import argparse
import json
from pathlib import Path

from sesh.evaluation.contracts import EvaluationInputError, parse_json, read_artifact
from sesh.providers import AgentRequest, AgentResult
from sesh.providers.codex import CodexProvider

from . import benchmark


class FakeProvider:
    """Return explicit simulated observations, without executing a provider."""

    identity = "fake"
    version = "1"
    live = False

    def __init__(self, root: Path):
        path = root / "contexts/java/skills/java-unit-testing/evals/fixtures/controlled-responses.json"
        self.responses = parse_json(read_artifact(root, path))["responses"]["test-planning"]

    def run(self, request: AgentRequest) -> AgentResult:
        if request.output_schema:
            return AgentResult(
                json.dumps(
                    {
                        "assertion_id": "meaningful-state-check",
                        "status": "Inconclusive",
                        "evidence": [],
                        "explanation": "This is a simulated grader response.",
                        "limitations": ["No agent was invoked."],
                    }
                )
            )
        for fragment, scenario in (
            ("JSON test plan", "structured-plan"),
            ("rejected_cases listing", "invalid-counts"),
            ("repository unchanged", "behavioral-judgment"),
        ):
            if fragment in request.prompt:
                return AgentResult(json.dumps(self.responses[scenario]))
        return AgentResult(error="missing-fake-response")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", default="java")
    parser.add_argument("--skill", default="java-unit-testing")
    parser.add_argument(
        "--mode", choices=("skill-vs-no-skill", "champion-challenger"), default="skill-vs-no-skill"
    )
    parser.add_argument("--champion-catalog", type=Path)
    parser.add_argument("--candidate-catalog", type=Path)
    parser.add_argument(
        "--replay", type=Path, help="Explicitly export authorized responses to a new private file."
    )
    parser.add_argument("--live", action="store_true", help="Opt in to live Codex calls after authorization.")
    parser.add_argument("--model")
    parser.add_argument("--grader-model")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--timeout", type=int, default=90)
    parser.add_argument("--max-provider", type=int, default=6)
    parser.add_argument("--max-grader", type=int, default=2)
    args = parser.parse_args()
    if args.live and (not args.model or not args.grader_model):
        parser.error("--live requires explicit --model and --grader-model.")
    root = Path.cwd()
    try:
        provider = CodexProvider(authorized=True) if args.live else FakeProvider(root)
        report = benchmark(
            root,
            provider,
            args.context,
            args.skill,
            model=args.model or "fake",
            grader_model=args.grader_model or "fake",
            mode=args.mode,
            champion_catalog=args.champion_catalog,
            candidate_catalog=args.candidate_catalog,
            replay_path=args.replay,
            runs=args.runs,
            timeout=args.timeout,
            max_provider=args.max_provider,
            max_grader=args.max_grader,
            live_authorized=args.live,
        )
    except (EvaluationInputError, ValueError) as error:
        parser.exit(2, f"Benchmark preflight error: {error}\n")
    print(json.dumps(report, indent=2, allow_nan=False))
    return int(report["stopped"] is not None)


if __name__ == "__main__":
    raise SystemExit(main())
