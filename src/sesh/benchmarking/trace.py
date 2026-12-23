"""Observe explicit selection and verified file reads in a controlled local turn."""

from pathlib import Path

from sesh.evaluation.contracts import EvaluationInputError, read_artifact

from .workspace import Snapshot


class LocalTrace:
    def __init__(self, workspace: Path, snapshot: Snapshot):
        self._workspace = workspace
        self._snapshot = snapshot
        self._files = {path.as_posix(): data for path, data in snapshot.files}
        self._selected: bool | None = None
        self._reads: set[str] = set()

    def select(self, skill: str | None) -> None:
        """Record a routing decision. None explicitly selects no Skill."""
        if self._selected is not None or skill not in (None, self._snapshot.name):
            raise EvaluationInputError("Invalid or repeated local Skill selection.")
        self._selected = skill is not None

    def read(self, name: str) -> bytes:
        if name not in self._files:
            raise EvaluationInputError("File is outside the selected snapshot.")
        path = self._workspace / ".agents" / "skills" / self._snapshot.name / name
        data = read_artifact(self._workspace, path)
        if data != self._files[name]:
            raise EvaluationInputError("Local trace input differs from the frozen snapshot.")
        self._reads.add(name)
        return data

    def observations(self) -> dict:
        if self._selected is None and not self._reads:
            return {}
        references = sorted(self._reads - {"SKILL.md"})
        return {
            "snapshot_sha256": self._snapshot.describe()["sha256"],
            "activation_observed": self._selected,
            "activation_source": "fixture" if self._selected is not None else None,
            "skill_file_read": "SKILL.md" in self._reads,
            "references_loaded": references,
            "reference_load_observed": bool(references),
            "reference_load_source": "fixture",
        }
