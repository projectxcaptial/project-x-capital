"""Reputation — official board. Does not vote on entries."""

from __future__ import annotations

from agents.base_agent import BaseAgent, Event
from agents.roster import ROSTER


class ReputationAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="reputation")

    def snapshot(self, agents: dict) -> Event:
        board = {name: float(getattr(agents[name], "reputation", 0.0)) for name in ROSTER}
        return self.emit("reputation.board", {"board": board})
