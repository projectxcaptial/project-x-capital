"""Mistake Analysis — Autopsy. Reconstructs kill/veto/loss from Memory."""

from typing import Any

from agents.base_agent import BaseAgent, Event


class AutopsyAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="autopsy")

    def review(self, rows: list[dict[str, Any]] | None = None) -> Event:
        rows = rows or []
        interesting = [
            r
            for r in rows
            if r.get("type") in {"risk.kill", "risk.veto", "execution.close", "execution.error"}
        ]
        return self.emit(
            "mistake.autopsy",
            {"reviewed": len(rows), "cases": len(interesting), "note": "no case opened" if not interesting else "see Memory"},
        )
