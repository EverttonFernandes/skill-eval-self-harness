"""Run the controlled JSON demonstration from the repository root."""

import argparse
import json
from pathlib import Path

from . import EvaluationInputError, evaluate_skill
from .contracts import read_artifact


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    root = Path.cwd()
    fixture = root / "contexts/java/skills/java-unit-testing/evals/fixtures/controlled-responses.json"
    try:
        results = evaluate_skill(
            root / "contexts",
            root / "schemas",
            "java",
            "java-unit-testing",
            read_artifact(root, fixture),
            origin="synthetic",
        )
    except EvaluationInputError as error:
        parser.exit(2, f"Evaluation input error: {error}\n")
    print(json.dumps(results, indent=2, allow_nan=False))
    observed = [[case["status"] for case in result["scenarios"]] for result in results]
    return 0 if observed == [["Passed", "Failed", "Not Executed", "Passed", "Passed", "Passed"]] else 1


if __name__ == "__main__":
    raise SystemExit(main())
