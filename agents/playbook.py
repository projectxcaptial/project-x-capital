"""Trading Learning — Playbook. Lessons only. Not a signal."""

from typing import Any

from agents.base_agent import BaseAgent, Event


class PlaybookAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="playbook")
        self.lessons: list[str] = []

    def add(self, lesson: str, source: dict[str, Any] | None = None) -> Event:
        if lesson:
            self.lessons.append(lesson)
        return self.emit(
            "learn.playbook",
            {"lesson": lesson or None, "count": len(self.lessons), "source": source},
        )
