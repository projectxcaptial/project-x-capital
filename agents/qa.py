"""Engineering — QA. Contract checks. Does not trade."""

from agents.base_agent import BaseAgent, Event
from agents.roster import ROSTER


class QaAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="qa")

    def check(self, present: list[str]) -> Event:
        missing = [name for name in ROSTER if name not in present]
        return self.emit("eng.qa", {"missing_agents": missing, "ok": not missing})
