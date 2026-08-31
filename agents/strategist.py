"""Strategist — setup or PASS. Never sizes."""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent, Event


class StrategistAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="strategist")

    def propose(self, snapshot: dict[str, Any] | None, macro: dict[str, Any] | None) -> Event:
        if not snapshot or snapshot.get("last") is None:
            return self.emit("strategist.pass", {"reason": "MISSING quote"})
        return self.emit(
            "strategist.pass",
            {
                "instrument": snapshot.get("instrument"),
                "reason": "no invalidation — no setup",
            },
        )
