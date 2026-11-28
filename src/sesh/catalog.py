"""Discover logical contexts and validate Skill snapshots in a local checkout."""

import tomllib
from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

from .structure import (
    IDENTIFIER,
    StructuralError,
    checked_path,
    local_references,
    parse_frontmatter,
    read_document,
    resolve_reference,
)


@dataclass(frozen=True)
class Context:
    """A logical collection of Skills with a versioned manifest."""

    identifier: str
    name: str
    description: str
    path: Path


@dataclass(frozen=True)
class Skill:
    """A validated Skill and its unresolved instruction text."""

    name: str
    description: str
    context_id: str
    path: Path
    body: str
    references: tuple[Path, ...]
    dependencies: tuple[str, ...]


@dataclass(frozen=True, order=True)
class Diagnostic:
    """An actionable error addressed to a path relative to the catalog root."""

    path: str
    code: str
    message: str


@dataclass(frozen=True)
class Catalog:
    """A complete valid snapshot or a sorted sequence of diagnostics."""

    contexts: tuple[Context, ...] = ()
    skills: tuple[Skill, ...] = ()
    diagnostics: tuple[Diagnostic, ...] = ()

    @property
    def valid(self) -> bool:
        return not self.diagnostics


def _message(error: Exception) -> str:
    if isinstance(error, FileNotFoundError):
        return "Required path does not exist."
    if isinstance(error, OSError):
        return f"Cannot access path (OS error {error.errno})."
    if isinstance(error, UnicodeDecodeError):
        return "Expected a UTF-8 document."
    if isinstance(error, tomllib.TOMLDecodeError):
        return "Malformed TOML manifest."
    return str(error)


def _load_context(root: Path, directory: Path) -> tuple[Context, dict[str, list[str]]]:
    manifest = tomllib.loads(read_document(root, directory / "context.toml"))
    unknown = sorted(manifest.keys() - {"id", "name", "description", "schema_version", "dependencies"})
    if unknown:
        raise StructuralError(f"Unknown manifest fields: {', '.join(unknown)}.")
    if type(manifest.get("schema_version")) is not int or manifest["schema_version"] != 1:
        raise StructuralError("Expected context schema_version 1.")
    for field in ("id", "name", "description"):
        if not isinstance(manifest.get(field), str) or not manifest[field].strip():
            raise StructuralError(f"Expected a non-empty string for {field!r}.")
    identifier = manifest["id"]
    if not IDENTIFIER.fullmatch(identifier) or identifier != directory.name:
        raise StructuralError("Context id must match the lowercase kebab-case directory name.")

    dependencies = manifest.get("dependencies", {})
    if not isinstance(dependencies, dict):
        raise StructuralError("Expected a dependencies table keyed by Skill name.")
    for name, targets in sorted(dependencies.items()):
        if (
            not IDENTIFIER.fullmatch(name)
            or not isinstance(targets, list)
            or any(not isinstance(target, str) or not IDENTIFIER.fullmatch(target) for target in targets)
            or len(set(targets)) != len(targets)
        ):
            raise StructuralError(f"Invalid dependency list for Skill {name!r}.")
    return Context(identifier, manifest["name"], manifest["description"], directory), dependencies


def _load_skill(
    root: Path, directory: Path, context: Context, dependencies: list[str]
) -> tuple[Skill, list[Diagnostic]]:
    source = directory / "SKILL.md"
    metadata, body = parse_frontmatter(read_document(root, source))
    name = metadata["name"]
    if len(name) > 64 or not IDENTIFIER.fullmatch(name) or name != directory.name:
        raise StructuralError(
            "Skill name must match its lowercase kebab-case directory and have at most 64 characters."
        )
    if len(metadata["description"]) > 1024:
        raise StructuralError("Skill description must have at most 1024 characters.")
    if not body.strip():
        raise StructuralError("Expected a non-empty Skill instruction body.")

    references: set[Path] = set()
    diagnostics = []
    for destination in local_references(body):
        try:
            target = resolve_reference(root, directory, destination)
            if target is not None:
                references.add(target)
        except (OSError, StructuralError) as error:
            diagnostics.append(
                Diagnostic(
                    source.relative_to(root).as_posix(),
                    "invalid-reference",
                    f"{destination!r}: {_message(error)}",
                )
            )

    skill = Skill(
        name,
        metadata["description"],
        context.identifier,
        directory,
        body,
        tuple(sorted(references)),
        tuple(sorted(dependencies)),
    )
    return skill, diagnostics


def _dependency_errors(root: Path, skills: list[Skill]) -> list[Diagnostic]:
    diagnostics = []
    by_name: dict[str, list[Skill]] = {}
    for skill in skills:
        by_name.setdefault(skill.name, []).append(skill)

    graph: dict[str, tuple[str, ...]] = {}
    for skill in skills:
        source = (skill.path / "SKILL.md").relative_to(root).as_posix()
        if len(by_name[skill.name]) > 1:
            diagnostics.append(
                Diagnostic(source, "duplicate-skill", f"Skill name {skill.name!r} is not unique.")
            )
            continue
        resolved = []
        for target in skill.dependencies:
            if len(by_name.get(target, ())) != 1:
                diagnostics.append(
                    Diagnostic(source, "invalid-dependency", f"Missing or ambiguous Skill {target!r}.")
                )
            else:
                resolved.append(target)
        graph[skill.name] = tuple(resolved)

    try:
        TopologicalSorter(graph).prepare()
    except CycleError as error:
        cycle = error.args[1]
        diagnostics.append(
            Diagnostic(".", "dependency-cycle", "Skill dependency cycle: " + " -> ".join(cycle))
        )
    return diagnostics


def scan_catalog(root: Path) -> Catalog:
    """Scan the supplied contexts directory in a stable local checkout."""
    root = root.absolute()
    diagnostics: list[Diagnostic] = []
    contexts: list[Context] = []
    skills: list[Skill] = []

    def report(path: Path, code: str, message: str) -> None:
        diagnostics.append(Diagnostic(path.relative_to(root).as_posix(), code, message))

    def entries(path: Path) -> list[Path] | None:
        try:
            if path == root and path.is_symlink():
                raise StructuralError("Catalog root must not be a symbolic link.")
            return sorted(checked_path(root, path, directory=True).iterdir())
        except (OSError, StructuralError) as error:
            report(path, "invalid-directory", _message(error))
            return None

    for directory in entries(root) or ():
        manifest_path = directory / "context.toml"
        try:
            context, dependencies = _load_context(root, directory)
        except (OSError, UnicodeError, ValueError, RecursionError) as error:
            report(manifest_path, "invalid-context", _message(error))
            continue

        contexts.append(context)
        children = entries(directory / "skills")
        if children is None:
            continue
        if not children:
            report(directory / "skills", "empty-context", "Expected at least one Skill.")
        for name in sorted(dependencies.keys() - {child.name for child in children}):
            report(manifest_path, "invalid-dependency-owner", f"Skill {name!r} is missing from this context.")

        for child in children:
            try:
                skill, reference_errors = _load_skill(root, child, context, dependencies.get(child.name, []))
            except (OSError, UnicodeError, StructuralError) as error:
                report(child / "SKILL.md", "invalid-skill", _message(error))
                continue
            skills.append(skill)
            diagnostics.extend(reference_errors)

    diagnostics.extend(_dependency_errors(root, skills))
    if diagnostics:
        return Catalog(diagnostics=tuple(sorted(set(diagnostics))))
    return Catalog(tuple(contexts), tuple(skills))
