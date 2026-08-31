"""HR — Conduct. Process-violation flags to Governance. Does not trade."""

from typing import Any

from agents.base_agent import BaseAgent, Event


class ConductAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="conduct")

    def review(self, flags: list[dict[str, Any]] | None = None) -> Event:
        items = flags or []
        return self.emit("hr.conduct", {"flags": items, "escalate": bool(items)})
