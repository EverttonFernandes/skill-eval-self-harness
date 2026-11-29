"""Explicit export of authorized generation responses for independent evidence review."""

import json
import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import BinaryIO

from sesh.evaluation.contracts import (
    MAX_ARTIFACT_BYTES,
    EvaluationInputError,
    digest,
    parse_json,
    read_artifact,
)


@contextmanager
def reserve_replay(path: Path) -> Iterator[BinaryIO]:
    try:
        stream = open(path, "xb", opener=lambda name, flags: os.open(name, flags, 0o600))
    except OSError as error:
        raise EvaluationInputError("Cannot create the evaluator-selected replay file.") from error
    complete = False
    try:
        with stream:
            yield stream
        complete = True
    finally:
        if not complete:
            path.unlink(missing_ok=True)


def write_replay(stream: BinaryIO, outputs: dict[str, str]) -> None:
    data = json.dumps(outputs, sort_keys=True, ensure_ascii=True).encode()
    if len(data) > MAX_ARTIFACT_BYTES:
        raise EvaluationInputError("Replay exceeds 1 MiB.")
    stream.write(data)


def read_replay(path: Path) -> dict[str, str]:
    path = path.absolute()
    outputs = parse_json(read_artifact(path.parent, path))
    try:
        if isinstance(outputs, dict) and all(
            isinstance(value, str) and digest(value.encode()) == key for key, value in outputs.items()
        ):
            return outputs
    except UnicodeEncodeError as error:
        raise EvaluationInputError("Replay output is not valid UTF-8.") from error
    raise EvaluationInputError("Invalid replay response fingerprint.")
