"""Shared PXC agent contract. Every specialist subclasses this."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Event:
    type: str
    payload: dict[str, Any]
    source: str


@dataclass
class BaseAgent:
    agent_id: str
    reputation: float = 0.0
    inbox: list[Event] = field(default_factory=list)

    def ingest(self, event: Event) -> None:
        self.inbox.append(event)

    def emit(self, type: str, payload: dict[str, Any]) -> Event:
        return Event(type=type, payload=payload, source=self.agent_id)

    def score(self, delta: float) -> float:
        self.reputation += delta
        return self.reputation
