"""Teacher — updates factor weights after close or 08:00. Never mid-ticket."""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent, Event


class TeacherAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="teacher")
        self.weights = {
            "carry": 0.2,
            "momentum": 0.2,
            "mean_reversion": 0.2,
            "session": 0.2,
            "event": 0.2,
        }

    def after_close(self, closed: list[dict[str, Any]] | None) -> Event:
        if not closed:
            return self.emit(
                "teacher.update",
                {"weights": dict(self.weights), "reason": "no closed trades — no step"},
            )
        return self.emit(
            "teacher.update",
            {"weights": dict(self.weights), "reason": "step reserved until Reputation ledger exists"},
        )
