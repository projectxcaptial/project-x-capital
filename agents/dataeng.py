"""Engineering — Data. Feed and calendar quality. Does not trade."""

from typing import Any

from agents.base_agent import BaseAgent, Event


class DataEngAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="dataeng")

    def check(self, snapshot: dict[str, Any] | None = None) -> Event:
        missing = list((snapshot or {}).get("missing") or [])
        if snapshot is None:
            missing.append("snapshot")
        return self.emit("eng.data", {"missing": missing, "stale": bool(missing)})
