"""Execution — speaks the ticket after Risk PASS. Never resizes."""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent, Event


class ExecutionAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="execution")

    def ticket(self, risk_event: Event, session_mode: str = "paper") -> Event:
        if risk_event.type != "risk.pass" or not risk_event.payload.get("ok"):
            return self.emit(
                "execution.error",
                {"reason": "no Risk PASS", "mode": session_mode},
            )
        if session_mode.lower() == "live":
            return self.emit(
                "execution.error",
                {"reason": "live not authorized", "mode": session_mode},
            )
        payload = dict(risk_event.payload)
        payload["mode"] = "PAPER"
        payload["fill"] = None
        return self.emit("execution.ticket", payload)
