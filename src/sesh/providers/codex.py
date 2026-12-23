"""Codex CLI adapter for the documented non-interactive JSONL interface."""

import json
import os
import selectors
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from . import AgentRequest, AgentResult

MAX_OUTPUT = 1024 * 1024
EVENT_TYPES = {
    "thread.started",
    "turn.started",
    "turn.completed",
    "turn.failed",
    "error",
    "item.started",
    "item.updated",
    "item.completed",
}
TOOL_TYPES = {"command_execution", "file_change", "mcp_tool_call", "web_search"}
ITEM_TYPES = TOOL_TYPES | {"agent_message", "reasoning", "todo_list", "error"}


def _error_category(text: str) -> str:
    text = text.lower()
    if any(item in text for item in ("rate limit", "429", "usage limit", "quota")):
        return "rate-limit"
    if any(item in text for item in ("unauthorized", "authentication", "401", "invalid api key")):
        return "authentication"
    return "provider-error"


def normalize(raw: bytes, exit_code: int) -> AgentResult:
    try:
        events = [json.loads(line) for line in raw.splitlines() if line.strip()]
        if not all(isinstance(event, dict) and isinstance(event.get("type"), str) for event in events):
            raise ValueError
    except (ValueError, UnicodeError, RecursionError):
        return AgentResult(error="invalid-jsonl")

    summaries = []
    usage: dict[str, int] = {}
    messages = []
    completions = 0
    tools = set()
    failed = False
    error = None
    for event in events:
        kind = event["type"]
        summaries.append({"type": kind if kind in EVENT_TYPES else "unknown"})
        if kind in {"turn.failed", "error"}:
            error = _error_category(str(event.get("error", event.get("message", ""))))
            failed |= kind == "turn.failed"
        if kind == "item.completed":
            item = event.get("item")
            if not isinstance(item, dict):
                return AgentResult(error="invalid-jsonl")
            item_type = item.get("type")
            if not isinstance(item_type, str):
                continue
            if item_type in ITEM_TYPES:
                summaries[-1]["item_type"] = item_type
            if item_type == "agent_message" and isinstance(item.get("text"), str):
                messages.append(item["text"])
            if item_type in TOOL_TYPES and isinstance(item.get("id"), str):
                tools.add(item["id"])
        if kind == "turn.completed":
            completions += 1
            observed = event.get("usage")
            if isinstance(observed, dict):
                for key in ("input_tokens", "output_tokens", "cached_input_tokens"):
                    value = observed.get(key)
                    if type(value) is int and value >= 0:
                        usage[key] = value
    if "input_tokens" in usage and "output_tokens" in usage:
        usage["total_tokens"] = usage["input_tokens"] + usage["output_tokens"]
    if completions == 1:
        usage["tool_calls"] = len(tools)
    response = messages[-1] if messages and completions == 1 and not exit_code and not failed else None
    return AgentResult(
        response, None if response is not None else error or "incomplete-turn", usage, tuple(summaries)
    )


def _run_bounded(
    args: list[str], env: dict[str, str], cwd: Path, prompt: str, timeout: int
) -> tuple[int, bytes, bytes]:
    deadline = time.monotonic() + timeout
    with tempfile.TemporaryFile() as stream:
        stream.write(prompt.encode("utf-8"))
        stream.seek(0)
        with subprocess.Popen(
            args,
            cwd=cwd,
            env=env,
            stdin=stream,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        ) as process:
            assert process.stdout is not None and process.stderr is not None
            stdout_fd, stderr_fd = process.stdout.fileno(), process.stderr.fileno()
            output = {stdout_fd: bytearray(), stderr_fd: bytearray()}
            try:
                with selectors.DefaultSelector() as selector:
                    for pipe in output:
                        selector.register(pipe, selectors.EVENT_READ)
                    while selector.get_map():
                        remaining = deadline - time.monotonic()
                        if remaining <= 0 or not (ready := selector.select(remaining)):
                            raise TimeoutError
                        for key, _ in ready:
                            chunk = os.read(key.fd, 65536)
                            if not chunk:
                                selector.unregister(key.fileobj)
                                continue
                            output[key.fd].extend(chunk)
                            if sum(map(len, output.values())) > MAX_OUTPUT:
                                raise OverflowError
                return (
                    process.wait(timeout=max(0, deadline - time.monotonic())),
                    bytes(output[stdout_fd]),
                    bytes(output[stderr_fd]),
                )
            finally:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass


class CodexProvider:
    identity = "codex"
    live = True

    def __init__(self, *, authorized: bool, executable: str = "codex"):
        if not authorized:
            raise ValueError("Live provider use requires explicit authorization.")
        if sys.platform != "linux":
            raise ValueError("The restricted Codex adapter currently requires Linux.")
        resolved_executable = shutil.which(executable)
        if not resolved_executable:
            raise ValueError("Codex CLI is unavailable.")
        self.executable = str(Path(resolved_executable).resolve())
        try:
            help_text = subprocess.check_output([self.executable, "exec", "--help"], text=True, timeout=5)
            self.version = subprocess.check_output(
                [self.executable, "--version"], text=True, timeout=5
            ).strip()
        except (OSError, subprocess.SubprocessError) as error:
            raise ValueError("Codex CLI preflight failed.") from error
        if not all(
            flag in help_text
            for flag in ("--ephemeral", "--ignore-rules", "--strict-config", "--output-schema")
        ):
            raise ValueError("Codex CLI does not expose the required flags.")
        if not os.environ.get("CODEX_API_KEY"):
            raise ValueError("A dedicated CODEX_API_KEY is required for this isolated adapter.")

    def command(self, request: AgentRequest) -> list[str]:
        executable = json.dumps(self.executable, ensure_ascii=False)
        filesystem = 'permissions.benchmark.filesystem={":minimal"="read",":workspace_roots"={"."="read"},'
        args = [
            self.executable,
            "-a",
            "never",
            "exec",
            "--json",
            "--ephemeral",
            "--ignore-rules",
            "--strict-config",
            "--skip-git-repo-check",
            "--color",
            "never",
            "-c",
            'default_permissions="benchmark"',
            "-c",
            filesystem + executable + '="read"}',
            "-c",
            "permissions.benchmark.network.enabled=false",
            "-c",
            'shell_environment_policy.inherit="none"',
            "-c",
            "allow_login_shell=false",
            "-c",
            'web_search="disabled"',
            "--model",
            request.model,
            "--cd",
            str(request.workspace),
        ]
        if request.output_schema:
            args += ["--output-schema", str(request.output_schema)]
        return [*args, "-"]

    def run(self, request: AgentRequest) -> AgentResult:
        start = time.monotonic()
        try:
            with tempfile.TemporaryDirectory(prefix="sesh-codex-home-") as directory:
                home = Path(directory)
                for subdirectory in ("codex", "config"):
                    (home / subdirectory).mkdir(mode=0o700)
                env = {
                    "HOME": str(home),
                    "CODEX_HOME": str(home / "codex"),
                    "XDG_CONFIG_HOME": str(home / "config"),
                    "PATH": "/usr/bin:/bin",
                    "LANG": "C.UTF-8",
                    "CODEX_API_KEY": os.environ["CODEX_API_KEY"],
                }
                exit_code, raw, stderr = _run_bounded(
                    self.command(request), env, request.workspace, request.prompt, request.timeout
                )
                result = normalize(raw, exit_code)
                if exit_code and result.error in {"invalid-jsonl", "incomplete-turn"}:
                    result = AgentResult(
                        error=_error_category((raw + stderr).decode("utf-8", "replace")),
                        metrics=result.metrics,
                        events=result.events,
                    )
        except (TimeoutError, subprocess.TimeoutExpired):
            result = AgentResult(error="timeout")
        except OverflowError:
            result = AgentResult(error="output-limit")
        except (OSError, KeyError):
            result = AgentResult(error="provider-unavailable")
        return AgentResult(
            result.response,
            result.error,
            {**result.metrics, "duration_ms": round(1000 * (time.monotonic() - start))},
            result.events,
        )
