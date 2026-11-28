"""Snapshot and materialize validated instruction-only Skills."""

import json
from dataclasses import dataclass
from pathlib import Path

from sesh import Skill, scan_catalog
from sesh.evaluation.contracts import EvaluationInputError, digest, read_artifact


def resolve_skill(catalog_root: Path, context_id: str, skill_id: str) -> Skill:
    catalog = scan_catalog(catalog_root)
    if not catalog.valid:
        raise EvaluationInputError("Invalid Skill catalog.")
    for skill in catalog.skills:
        if (skill.context_id, skill.name) == (context_id, skill_id):
            return skill
    raise EvaluationInputError("Selected Skill was not found.")


@dataclass(frozen=True)
class Snapshot:
    name: str
    files: tuple[tuple[Path, bytes], ...]

    def describe(self) -> dict:
        manifest = {path.as_posix(): digest(content) for path, content in self.files}
        return {
            "id": self.name,
            "sha256": digest(json.dumps(manifest, sort_keys=True).encode()),
            "files": manifest,
            "file_count": len(self.files),
            "skill_bytes": len(self.files[0][1]),
            "reference_count": len(self.files) - 1,
            "reference_bytes": sum(len(content) for _, content in self.files[1:]),
            "context_loaded": None,
        }

    def materialize(self, directory: Path) -> None:
        root = directory / ".agents" / "skills" / self.name
        for path, data in self.files:
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)


def snapshot(skill: Skill) -> Snapshot:
    root = skill.path
    files = [(Path("SKILL.md"), read_artifact(root, root / "SKILL.md"))]
    for path in sorted(set(skill.references) - {root / "SKILL.md"}):
        relative = path.relative_to(root)
        if relative.parts[0] != "references" or relative.suffix.lower() != ".md":
            raise EvaluationInputError("The initial benchmark supports Markdown References only.")
        files.append((relative, read_artifact(root, path)))
    return Snapshot(skill.name, tuple(files))
