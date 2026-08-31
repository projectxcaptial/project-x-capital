"""Engineering — Platform. Repo/config health. Does not trade."""

from agents.base_agent import BaseAgent, Event


class PlatformAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="platform")

    def check(self) -> Event:
        return self.emit(
            "eng.platform",
            {"config": "ok", "mode": "paper", "note": "no deploy without Governance"},
        )
