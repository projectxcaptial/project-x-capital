"""Reputation — official board. Process faults from Mistake Analysis. No entry votes."""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent, Event
from agents.roster import ROSTER

FAULT_DELTA = {
    "stale": ("eyes", -0.20),
    "skipped_stop": ("execution", -0.50),
    "missing_log": ("memory", -0.20),
    "live_in_paper": ("execution", -1.00),
    "resize": ("execution", -1.00),
}


class ReputationAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="reputation")

    def apply_faults(self, agents: dict, fault_event: Event) -> Event:
        codes = list((fault_event.payload or {}).get("codes") or [])
        applied: list[dict[str, Any]] = []
        for code in codes:
            if code not in FAULT_DELTA:
                continue
            target, delta = FAULT_DELTA[code]
            agent = agents.get(target)
            if agent is None:
                continue
            agent.score(delta)
            applied.append({"code": code, "target": target, "delta": delta})
        if applied:
            self.score(0.02)
        board = {name: float(getattr(agents[name], "reputation", 0.0)) for name in ROSTER}
        return self.emit(
            "reputation.faults",
            {"codes": codes, "applied": applied, "board": board},
        )

    def snapshot(self, agents: dict) -> Event:
        board = {name: float(getattr(agents[name], "reputation", 0.0)) for name in ROSTER}
        return self.emit("reputation.board", {"board": board})
