"""Exercise the real catalog-to-evidence workflow without a provider."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from sesh.evaluation import evaluate_skill

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "contexts/java/skills/java-unit-testing/evals/fixtures/controlled-responses.json"


class StructuredEvaluationTests(unittest.TestCase):
    def test_demo_reports_all_three_outcomes_and_preserves_inputs(self):
        tree = ROOT / "contexts"
        original = {path: path.read_bytes() for path in tree.rglob("*") if path.is_file()}
        run = subprocess.run(
            [sys.executable, "-m", "sesh.evaluation"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=15,
        )
        (result,) = json.loads(run.stdout)
        self.assertEqual(result["skill_id"], "java-unit-testing")
        self.assertEqual(result["response_bundle"]["origin"], "synthetic")
        self.assertEqual(
            result["response_bundle"]["sha256"], hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
        )
        self.assertEqual(
            [scenario["status"] for scenario in result["scenarios"]],
            ["Passed", "Failed", "Not Executed", "Passed", "Passed", "Passed"],
        )
        self.assertEqual(result["status"], "Failed")
        self.assertEqual({path: path.read_bytes() for path in tree.rglob("*") if path.is_file()}, original)

    def test_same_engine_evaluates_an_unrelated_context_and_scalar_response(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = root / "editorial"
            skill = context / "skills/copy-review"
            (skill / "evals").mkdir(parents=True)
            (context / "context.toml").write_text(
                'id = "editorial"\nname = "Editorial"\ndescription = "Review copy."\nschema_version = 1\n'
            )
            (skill / "SKILL.md").write_text(
                "---\nname: copy-review\ndescription: Review copy.\n---\nReview the copy.\n"
            )
            document = {
                "schema_version": 1,
                "id": "copy",
                "version": "1.0.0",
                "context_id": "editorial",
                "skill_id": "copy-review",
                "description": "Check copy.",
                "dataset": "development",
                "scenarios": [
                    {
                        "id": "simple",
                        "category": "capability",
                        "description": "Check type.",
                        "criticality": "required",
                        "prompt": "Return the edited title as a JSON string.",
                        "expected_behavior": "The response is a string.",
                        "assertions": [
                            {
                                "id": "type",
                                "kind": "deterministic",
                                "validator": "field-type",
                                "path": [],
                                "expected": "string",
                            }
                        ],
                    }
                ],
            }
            (skill / "evals/copy.contract.json").write_text(json.dumps(document))
            responses = b'{"schema_version":1,"id":"manual","responses":{"copy":{"simple":"Edited title"}}}'
            (result,) = evaluate_skill(root, ROOT / "schemas", "editorial", "copy-review", responses)
            self.assertEqual(result["status"], "Passed")
            self.assertEqual(result["response_bundle"]["origin"], "supplied")
