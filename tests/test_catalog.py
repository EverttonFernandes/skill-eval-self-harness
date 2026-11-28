"""Tests for structural discovery in isolated catalog directories."""

import os
import tempfile
import unittest
from pathlib import Path

from sesh import scan_catalog


class CatalogTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "contexts"
        self.root.mkdir()

    def context(self, name: str = "java", extra: str = "") -> Path:
        path = self.root / name
        (path / "skills").mkdir(parents=True)
        (path / "context.toml").write_text(
            f'id = "{name}"\nname = "Test Context"\ndescription = "Synthetic test context."\nschema_version = 1\n'
            + extra,
            encoding="utf-8",
        )
        return path

    def skill(self, context: Path, name: str = "unit-testing", body: str = "# Write tests") -> Path:
        path = context / "skills" / name
        path.mkdir()
        (path / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: Write unit tests.\n---\n{body}\n",
            encoding="utf-8",
        )
        return path

    def codes(self) -> list[str]:
        catalog = scan_catalog(self.root)
        self.assertFalse(catalog.valid)
        self.assertEqual((catalog.contexts, catalog.skills), ((), ()))
        return [item.code for item in catalog.diagnostics]

    def test_discovers_multiple_contexts_and_skills(self) -> None:
        java = self.context()
        python = self.context("python")
        self.skill(java, "java-unit-testing")
        self.skill(java, "java-review")
        self.skill(python, "python-testing")
        catalog = scan_catalog(self.root)
        self.assertTrue(catalog.valid)
        self.assertEqual([context.identifier for context in catalog.contexts], ["java", "python"])
        self.assertEqual(
            [(skill.context_id, skill.name) for skill in catalog.skills],
            [("java", "java-review"), ("java", "java-unit-testing"), ("python", "python-testing")],
        )
        self.assertEqual(catalog.skills[0].description, "Write unit tests.")
        self.assertEqual(catalog.skills[0].body, "# Write tests\n")

    def test_missing_skill_file(self) -> None:
        (self.skill(self.context()) / "SKILL.md").unlink()
        self.assertEqual(self.codes(), ["invalid-skill"])
        self.assertEqual(scan_catalog(self.root).diagnostics[0].path, "java/skills/unit-testing/SKILL.md")

    def test_malformed_and_unsupported_manifests(self) -> None:
        path = self.context()
        self.skill(path)
        for manifest in (
            "id = [",
            'id = "java"\nname = "Java"\ndescription = "Example"\nschema_version = 2',
            'id = "other"\nname = "Java"\ndescription = "Example"\nschema_version = 1',
            'id = "java"\nname = "Java"\ndescription = "Example"\nschema_version = true',
            'id = "java"\nschema_version = 1',
        ):
            with self.subTest(manifest=manifest):
                (path / "context.toml").write_text(manifest, encoding="utf-8")
                self.assertEqual(self.codes(), ["invalid-context"])

    def test_invalid_context_layout(self) -> None:
        path = self.context()
        self.assertEqual(self.codes(), ["empty-context"])
        (path / "skills").rmdir()
        (path / "skills").touch()
        self.assertEqual(self.codes(), ["invalid-directory"])
        (path / "context.toml").unlink()
        self.assertEqual(self.codes(), ["invalid-context"])

    def test_invalid_frontmatter(self) -> None:
        path = self.skill(self.context()) / "SKILL.md"
        for contents in (
            "# No frontmatter",
            "---\nname: unit-testing",
            "---\nname: [\n---\nBody",
            "---\nname: unit-testing\n---\nBody",
            "---\nname: unit-testing\ndescription: '  '\n---\nBody",
            "---\nname: WrongName\ndescription: Task\n---\nBody",
            "---\nname: other\ndescription: Task\n---\nBody",
            "---\nname: unit-testing\ndescription: 123\n---\nBody",
            "---\nname: unit-testing\nname: other\ndescription: Task\n---\nBody",
            "---\nname: unit-testing\ndescription: &description Task\n---\nBody",
            "---\nname: unit-testing\ndescription: !!str Task\n---\nBody",
            "---\nname: unit-testing\ndescription: Task\n---\n",
        ):
            with self.subTest(contents=contents):
                path.write_text(contents, encoding="utf-8")
                self.assertEqual(self.codes(), ["invalid-skill"])

    def test_loads_multiline_description(self) -> None:
        path = self.skill(self.context()) / "SKILL.md"
        path.write_text(
            "---\r\nname: unit-testing\r\ndescription: >-\r\n  Write unit tests.\r\n"
            "  Use fixed inputs.\r\n---\r\nBody\r\n",
            encoding="utf-8",
        )
        self.assertEqual(scan_catalog(self.root).skills[0].description, "Write unit tests. Use fixed inputs.")

    def test_duplicate_names_are_reported_for_both_contexts(self) -> None:
        self.skill(self.context())
        self.skill(self.context("other"))
        self.assertEqual(self.codes(), ["duplicate-skill", "duplicate-skill"])

    def test_resolves_commonmark_references_without_reading_targets(self) -> None:
        path = self.skill(
            self.context(),
            body="[guide][g]\n\n[g]: <references/testing patterns.md#example>\n\n"
            "![diagram](figure.svg)\n\n`[skip](ignored.md)`\n\n"
            "```sh\n[skip](ignored.md)\n```\n\n[web](https://example.com) [heading](#heading)",
        )
        (path / "references").mkdir()
        (path / "references" / "testing patterns.md").write_bytes(b"\xff")
        (path / "figure.svg").touch()
        catalog = scan_catalog(self.root)
        self.assertTrue(catalog.valid)
        self.assertEqual(
            catalog.skills[0].references, (path / "figure.svg", path / "references/testing patterns.md")
        )

    def test_broken_and_unsafe_references(self) -> None:
        context = self.context()
        path = self.skill(context) / "SKILL.md"
        (context / "outside.md").touch()
        for destination in (
            "missing.md",
            "../../outside.md",
            "%2e%2e/../../outside.md",
            "/etc/passwd",
            "file:///etc/passwd",
            "//example.com/file",
            "references%5cfile.md",
            "bad%00name.md",
        ):
            with self.subTest(destination=destination):
                path.write_text(
                    f"---\nname: unit-testing\ndescription: Task\n---\n[link]({destination})",
                    encoding="utf-8",
                )
                self.assertEqual(self.codes(), ["invalid-reference"])
                self.assertIn(destination, scan_catalog(self.root).diagnostics[0].message)

    def test_resolves_cross_context_dependencies(self) -> None:
        java = self.context(extra='[dependencies]\nunit-testing = ["python-testing"]\n')
        self.skill(java)
        self.skill(self.context("python"), "python-testing")
        self.assertEqual(scan_catalog(self.root).skills[0].dependencies, ("python-testing",))

    def test_missing_dependency_and_invalid_owner(self) -> None:
        java = self.context(
            extra='[dependencies]\nunit-testing = ["missing"]\nwrong-owner = ["unit-testing"]\n'
        )
        self.skill(java)
        self.assertCountEqual(self.codes(), ["invalid-dependency", "invalid-dependency-owner"])

    def test_invalid_dependency_types(self) -> None:
        self.skill(self.context(extra="[dependencies]\nunit-testing = [true]\n"))
        self.assertEqual(self.codes(), ["invalid-context"])

    def test_detects_cycles(self) -> None:
        java = self.context(extra='[dependencies]\nunit-testing = ["second"]\nsecond = ["unit-testing"]\n')
        self.skill(java)
        self.skill(java, "second")
        self.assertEqual(self.codes(), ["dependency-cycle"])

    def test_symlinks_cannot_escape_catalog_or_skill_boundaries(self) -> None:
        outside = self.root.parent / "outside"
        outside.mkdir()
        (outside / "readme.md").touch()
        context = self.context()
        skill = self.skill(context, body="[link](references/readme.md)")
        try:
            (skill / "references").symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError) as error:
            self.skipTest(f"Symlinks are unavailable: {error}")
        (self.root / "external-context").symlink_to(outside, target_is_directory=True)
        (context / "skills" / "external-skill").symlink_to(outside, target_is_directory=True)
        self.assertCountEqual(self.codes(), ["invalid-context", "invalid-skill", "invalid-reference"])

    def test_symlinked_source_and_catalog_root_are_rejected(self) -> None:
        skill = self.skill(self.context())
        source = skill / "SKILL.md"
        external = source.rename(self.root.parent / "outside.md")
        alias = self.root.parent / "alias"
        try:
            source.symlink_to(external)
            alias.symlink_to(self.root, target_is_directory=True)
        except (OSError, NotImplementedError) as error:
            self.skipTest(f"Symlinks are unavailable: {error}")
        self.assertEqual(self.codes(), ["invalid-skill"])
        self.assertEqual(scan_catalog(alias).diagnostics[0].code, "invalid-directory")

    @unittest.skipUnless(hasattr(os, "mkfifo"), "Named pipes are unavailable.")
    def test_rejects_special_files_before_opening(self) -> None:
        source = self.skill(self.context()) / "SKILL.md"
        source.unlink()
        os.mkfifo(source)
        self.assertEqual(self.codes(), ["invalid-skill"])

    def test_does_not_execute_instructions_or_scripts(self) -> None:
        path = self.skill(self.context(), body="[Run script](script.sh)\n\n```sh\ntouch executed\n```")
        script = path / "script.sh"
        marker = path / "executed"
        script.write_text(f"#!/bin/sh\ntouch '{marker}'\n", encoding="utf-8")
        script.chmod(0o755)
        self.assertTrue(scan_catalog(self.root).valid)
        self.assertFalse(marker.exists())

    def test_diagnostics_are_stable_and_sorted(self) -> None:
        self.skill(self.context("zulu"), body="[z](missing-z) [a](missing-a)")
        self.skill(self.context("alpha"), "alpha-testing", body="[b](missing-b)")
        first = scan_catalog(self.root).diagnostics
        self.assertEqual(len(first), 3)
        self.assertEqual(first, tuple(sorted(first)))
        self.assertEqual(first, scan_catalog(self.root).diagnostics)

    def test_reference_skill_passes_structural_validation(self) -> None:
        root = Path(__file__).resolve().parents[1] / "contexts"
        catalog = scan_catalog(root)
        self.assertEqual(catalog.diagnostics, ())
        skill = next(skill for skill in catalog.skills if skill.name == "java-unit-testing")
        self.assertEqual(skill.context_id, "java")
        self.assertEqual(
            {path.name for path in skill.references},
            {"mocking-guidelines.md", "testing-patterns.md"},
        )
