"""Test catalog parser limits and actionable diagnostics."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from sesh import scan_catalog
from sesh.structure import StructuralError, resolve_reference


class StructureLimitsTests(unittest.TestCase):
    def test_skill_resource_limits_and_utf8_report_specific_errors(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            context = root / "test"
            source = context / "skills/demo/SKILL.md"
            source.parent.mkdir(parents=True)
            (context / "context.toml").write_text(
                'id = "test"\nname = "Test"\ndescription = "Example"\nschema_version = 1\n'
            )
            for text, message in (
                (b" " * (1024 * 1024 + 1), "1 MiB size limit"),
                (b"\xff", "UTF-8 document"),
                (b"---\n" + b" " * 8193 + b"\n---\nBody", "8192-character limit"),
                (b"---\n- item\n---\nBody", "must be a mapping"),
                (b"---\nname: demo\ndescription: " + b"x" * 1025 + b"\n---\nBody", "1024 characters"),
            ):
                with self.subTest(message=message):
                    source.write_bytes(text)
                    catalog = scan_catalog(root)
                    self.assertFalse(catalog.valid)
                    self.assertIn(message, catalog.diagnostics[0].message)

    def test_manifest_rejects_unknown_fields_and_scalar_dependencies(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            context = root / "test"
            context.mkdir()
            manifest = context / "context.toml"
            valid = 'id = "test"\nname = "Test"\ndescription = "Example"\nschema_version = 1\n'
            for invalid, reason in (
                ("unknown=true", "Unknown manifest fields"),
                ("dependencies=1", "Expected a dependencies table"),
            ):
                with self.subTest(reason=reason):
                    manifest.write_text(valid + invalid)
                    self.assertIn(reason, scan_catalog(root).diagnostics[0].message)

    def test_rejects_malformed_url_before_resolving_paths(self):
        root = Path(".").absolute()
        for destination in ("bad-%FF.md", "https://[malformed"):
            with (
                self.subTest(destination=destination),
                self.assertRaisesRegex(StructuralError, "Malformed reference destination"),
            ):
                resolve_reference(root, root, destination)
