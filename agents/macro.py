"""Macro — regime label. Does not size or route."""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent, Event


class MacroAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="macro")

    def view(self, snapshot: dict[str, Any] | None) -> Event:
        if not snapshot or snapshot.get("last") is None:
            return self.emit("macro.view", {"regime": "unknown", "bias": "MISSING quote"})
        cal = snapshot.get("calendar_24h") or []
        regime = "event" if cal else "quiet"
        return self.emit("macro.view", {"regime": regime, "bias": "no directional call"})
