"""Parse and resolve repository artifacts without executing their contents."""

import re
import stat
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml
from markdown_it import MarkdownIt
from yaml.nodes import MappingNode, ScalarNode
from yaml.tokens import AliasToken, AnchorToken, TagToken

IDENTIFIER = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
MAX_DOCUMENT_BYTES = 1024 * 1024
STRING_TAG = "tag:yaml.org,2002:str"


class ReferenceMarkdown(MarkdownIt):
    """Expose every link destination to the catalog path policy."""

    def validateLink(self, url: str) -> bool:
        return True


MARKDOWN = ReferenceMarkdown("commonmark", {"html": False})


class StructuralError(ValueError):
    """A repository artifact violates the structural contract."""


def checked_path(root: Path, path: Path, *, directory: bool = False) -> Path:
    """Reject symlinks and special files in the path below a trusted root."""
    current = root
    parts = path.relative_to(root).parts
    for index, part in enumerate(parts):
        current /= part
        mode = current.lstat().st_mode
        if stat.S_ISLNK(mode):
            raise StructuralError("Symbolic links are not allowed.")
        needs_directory = directory or index < len(parts) - 1
        if needs_directory and not stat.S_ISDIR(mode):
            raise StructuralError("Expected a directory.")
        if not needs_directory and not stat.S_ISREG(mode):
            raise StructuralError("Expected a regular file.")
    return path


def read_document(root: Path, path: Path) -> str:
    with checked_path(root, path).open("rb") as stream:
        contents = stream.read(MAX_DOCUMENT_BYTES + 1)
    if len(contents) > MAX_DOCUMENT_BYTES:
        raise StructuralError("Document exceeds the 1 MiB size limit.")
    return contents.decode("utf-8")


def parse_frontmatter(document: str) -> tuple[dict[str, str], str]:
    lines = document.split("\n")
    if not lines or lines[0].rstrip("\r") != "---":
        raise StructuralError("SKILL.md must start with YAML frontmatter.")
    end = next((i for i, line in enumerate(lines[1:], 1) if line.rstrip("\r") == "---"), None)
    if end is None:
        raise StructuralError("Missing closing frontmatter delimiter.")

    header = "\n".join(lines[1:end])
    if len(header) > 8192:
        raise StructuralError("Frontmatter exceeds the 8192-character limit.")
    try:
        if any(isinstance(token, (AliasToken, AnchorToken, TagToken)) for token in yaml.scan(header)):
            raise StructuralError("YAML aliases, anchors, and explicit tags are not allowed.")
        node = yaml.compose(header, Loader=yaml.SafeLoader)
    except (yaml.YAMLError, RecursionError) as error:
        raise StructuralError("Malformed YAML frontmatter.") from error
    if not isinstance(node, MappingNode):
        raise StructuralError("Frontmatter must be a mapping.")

    metadata: dict[str, str] = {}
    for key, value in node.value:
        if not all(isinstance(item, ScalarNode) and item.tag == STRING_TAG for item in (key, value)):
            raise StructuralError("Frontmatter keys and values must be strings.")
        if key.value in metadata:
            raise StructuralError(f"Duplicate frontmatter field {key.value!r}.")
        metadata[key.value] = value.value

    for field in ("name", "description"):
        if not metadata.get(field, "").strip():
            raise StructuralError(f"Missing or empty frontmatter field {field!r}.")
    return metadata, "\n".join(lines[end + 1 :])


def local_references(body: str) -> Iterator[str]:
    """Yield CommonMark link and image destinations from the instruction body."""
    for block in MARKDOWN.parse(body):
        for token in block.children or ():
            if token.type in ("link_open", "image"):
                destination = token.attrGet("href" if token.type == "link_open" else "src")
                if isinstance(destination, str):
                    yield destination


def resolve_reference(root: Path, skill_path: Path, destination: str) -> Path | None:
    try:
        url = urlsplit(destination)
        relative = unquote(url.path, errors="strict")
    except (ValueError, UnicodeError) as error:
        raise StructuralError("Malformed reference destination.") from error
    if url.scheme.lower() in {"https", "http", "mailto"}:
        return None
    if url.scheme or url.netloc or relative.startswith("/"):
        raise StructuralError("Use a Skill-relative path or a supported external URL.")
    if not relative:
        return None
    parts = relative.split("/")
    if any(part in ("", "..") or re.search(r"[\\\\:\x00-\x1f\x7f]", part) for part in parts):
        raise StructuralError("Unsafe path in local reference.")
    return checked_path(root, skill_path.joinpath(*parts))
