"""Exercise structured predicates, deferred grading, and result serialization."""

import json
import unittest
from pathlib import Path

from sesh.evaluation import EvaluationInputError, evaluate_skill
from sesh.evaluation.contracts import schema_validator
from sesh.evaluation.runner import classify
from sesh.evaluation.validators import evaluate_assertion

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "contexts/java/skills/java-unit-testing/evals/fixtures/controlled-responses.json"


class RunnerTests(unittest.TestCase):
    def evaluate(self, bundle):
        (result,) = evaluate_skill(
            ROOT / "contexts",
            ROOT / "schemas",
            "java",
            "java-unit-testing",
            json.dumps(bundle).encode(),
            origin="synthetic",
        )
        return result

    def test_required_semantics_prevents_approval_after_objective_checks_pass(self):
        bundle = json.loads(FIXTURE.read_bytes())
        bundle["responses"]["test-planning"]["invalid-counts"]["rejected_cases"] = [0, 5]
        result = self.evaluate(bundle)
        self.assertEqual(
            [case["status"] for case in result["scenarios"]],
            ["Passed", "Passed", "Not Executed", "Passed", "Passed", "Passed"],
        )
        self.assertEqual(result["status"], "Not Executed")
        self.assertEqual(self.evaluate(bundle)["response_bundle"], result["response_bundle"])
        schema_validator(ROOT / "schemas", "evaluation-result").validate(json.loads(json.dumps(result)))

    def test_missing_and_extra_scenarios_fail_preflight(self):
        for action in ("remove", "add"):
            with self.subTest(action=action):
                bundle = json.loads(FIXTURE.read_bytes())
                scenarios = bundle["responses"]["test-planning"]
                if action == "remove":
                    scenarios.pop("invalid-counts")
                else:
                    scenarios["unexpected"] = None
                with self.assertRaisesRegex(EvaluationInputError, "Responses must match"):
                    self.evaluate(bundle)

    def test_response_contents_are_not_copied_into_evidence(self):
        bundle = json.loads(FIXTURE.read_bytes())
        bundle["responses"]["test-planning"]["structured-plan"]["framework"] = "sensitive-example"
        self.assertNotIn("sensitive-example", json.dumps(self.evaluate(bundle)))

    def test_paths_distinguish_missing_fields_and_explicit_null(self):
        assertion = {
            "id": "presence",
            "kind": "deterministic",
            "validator": "field-exists",
            "path": ["a", "b"],
        }
        self.assertEqual(evaluate_assertion(assertion, {"a": {}})["status"], "Failed")
        value = evaluate_assertion(assertion, {"a": {"b": None}})
        self.assertEqual(value["status"], "Passed")
        self.assertEqual(value["observation"]["observed_type"], "null")

    def test_equality_is_structural_and_does_not_coerce_booleans(self):
        assertion = {
            "id": "exact",
            "kind": "deterministic",
            "validator": "field-equals",
            "path": [],
            "expected": {"a": [1], "b": True},
        }
        self.assertEqual(evaluate_assertion(assertion, {"b": True, "a": [1]})["status"], "Passed")
        self.assertEqual(evaluate_assertion(assertion, {"b": 1, "a": [1]})["status"], "Failed")

    def test_status_priority_and_incomplete_required_work(self):
        self.assertEqual(classify(["Failed", "Error"]), "Error")
        self.assertEqual(classify(["Passed", "Not Executed"]), "Not Executed")
        self.assertEqual(classify(["Skipped", "Passed"]), "Skipped")
        self.assertEqual(classify([]), "Not Executed")

    def test_rejects_invalid_origin_skill_and_bundle_identity(self):
        bundle = FIXTURE.read_bytes()
        args = (ROOT / "contexts", ROOT / "schemas", "java")
        with self.assertRaisesRegex(EvaluationInputError, "Unknown response origin"):
            evaluate_skill(*args, "java-unit-testing", bundle, origin="invalid")
        with self.assertRaisesRegex(EvaluationInputError, "Skill were not found"):
            evaluate_skill(*args, "absent", bundle)
        unexpected = json.loads(bundle)
        unexpected["responses"]["unknown"] = unexpected["responses"].pop("test-planning")
        with self.assertRaisesRegex(EvaluationInputError, "discovered contract identifiers"):
            self.evaluate(unexpected)
        with self.assertRaisesRegex(EvaluationInputError, "Invalid Skill catalog"):
            evaluate_skill(ROOT / "absent", ROOT / "schemas", "java", "java-unit-testing", bundle)
