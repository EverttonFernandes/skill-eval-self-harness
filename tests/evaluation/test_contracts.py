"""Contract discovery, validation, and input boundary tests."""

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sesh.evaluation import EvaluationInputError, evaluate_skill
from sesh.evaluation.contracts import discover_contracts, parse_json, schema_validator

ROOT = Path(__file__).resolve().parents[2]
SKILL = Path("java/skills/java-unit-testing")
CONTRACT = Path("evals/test-planning.contract.json")
FIXTURE = ROOT / "contexts" / SKILL / "evals/fixtures/controlled-responses.json"


class ContractTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        shutil.copytree(ROOT / "contexts", self.root / "contexts")
        self.skill = self.root / "contexts" / SKILL
        self.source = self.skill / CONTRACT
        self.schema = schema_validator(ROOT / "schemas", "evaluation-contract")

    def discover(self):
        return discover_contracts(self.skill, self.schema, "java", "java-unit-testing")

    def test_valid_contract_and_content_identity(self):
        (original,) = self.discover()
        self.source.write_bytes(self.source.read_bytes() + b"\n")
        (changed,) = self.discover()
        self.assertEqual(original.document, changed.document)
        self.assertNotEqual(original.sha256, changed.sha256)

    def test_rejects_invalid_schema_and_contract_fields(self):
        original = self.source.read_text()
        for change in (
            lambda doc: doc.pop("version"),
            lambda doc: doc.update(schema_version=2),
            lambda doc: doc.update(context_id="unknown"),
            lambda doc: doc["scenarios"][0].pop("prompt"),
            lambda doc: doc["scenarios"][0].update(category="unknown"),
            lambda doc: doc["scenarios"][0]["assertions"][0].update(validator="arbitrary-command"),
            lambda doc: doc["scenarios"][0]["assertions"][0].pop("expected"),
            lambda doc: doc["scenarios"][2]["assertions"][0].update(validator="field-exists"),
        ):
            with self.subTest(change=change):
                doc = json.loads(original)
                change(doc)
                self.source.write_text(json.dumps(doc))
                with self.assertRaises(EvaluationInputError):
                    self.discover()

    def test_rejects_duplicate_contract_scenario_and_assertion_ids(self):
        duplicate = self.source.with_name("duplicate.contract.json")
        shutil.copyfile(self.source, duplicate)
        with self.assertRaisesRegex(EvaluationInputError, "Duplicate contract"):
            self.discover()
        duplicate.unlink()
        original = self.source.read_text()
        for key in ("scenario", "assertion"):
            doc = json.loads(original)
            if key == "scenario":
                doc["scenarios"].append(doc["scenarios"][0])
            else:
                doc["scenarios"][0]["assertions"].append(doc["scenarios"][0]["assertions"][0])
            self.source.write_text(json.dumps(doc))
            with self.assertRaisesRegex(EvaluationInputError, f"Duplicate {key}"):
                self.discover()

    def test_rejects_malformed_duplicate_nonfinite_and_oversized_json(self):
        for content in (b"{", b'{"version":1,"version":2}', b"NaN", b"1e1000", b" " * (1024 * 1024 + 1)):
            with self.subTest(content=content[:100]), self.assertRaises(EvaluationInputError):
                parse_json(content)

    def test_rejects_a_symlinked_contract(self):
        target = self.root / "outside.json"
        self.source.rename(target)
        try:
            self.source.symlink_to(target)
        except (OSError, NotImplementedError) as error:
            self.skipTest(f"Symlinks unavailable: {error}")
        with self.assertRaisesRegex(EvaluationInputError, "Missing or unsafe artifact"):
            self.discover()

    @patch("sesh.evaluation.runner.evaluate_assertion")
    def test_all_contracts_are_validated_before_any_response_is_evaluated(self, validator):
        self.source.with_name("z-invalid.contract.json").write_text("{}")
        with self.assertRaises(EvaluationInputError):
            evaluate_skill(
                self.root / "contexts", ROOT / "schemas", "java", "java-unit-testing", FIXTURE.read_bytes()
            )
        validator.assert_not_called()
