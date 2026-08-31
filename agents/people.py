"""HR — People. Attendance and onboarding flags. Does not trade."""

from agents.base_agent import BaseAgent, Event
from agents.roster import LABEL, ROSTER


class PeopleAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="people")

    def attendance(self, present: list[str]) -> Event:
        missing = [LABEL[n] for n in ROSTER if n not in present]
        return self.emit(
            "hr.people",
            {"headcount": len(present), "expected": len(ROSTER), "missing": missing},
        )
