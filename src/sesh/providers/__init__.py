"""Provider-neutral requests and normalized agent observations."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal, Protocol


@dataclass(frozen=True)
class AgentRequest:
    prompt: str
    model: str
    workspace: Path
    timeout: int
    output_schema: Path | None = None


@dataclass(frozen=True)
class SkillTelemetry:
    """An observed event, distinct from workspace availability."""

    observed: bool
    source: Literal["provider-event", "fixture"]


@dataclass(frozen=True)
class AgentResult:
    response: str | None = None
    error: str | None = None
    metrics: dict[str, int] = field(default_factory=dict)
    events: tuple[dict, ...] = ()
    activation: SkillTelemetry | None = None
    reference_load: SkillTelemetry | None = None


class AgentProvider(Protocol):
    identity: str
    version: str
    live: bool

    def run(self, request: AgentRequest) -> AgentResult: ...
