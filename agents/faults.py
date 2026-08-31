"""Mistake Analysis — Fault taxonomy. Feeds Reputation. Does not vote entries."""

from typing import Any

from agents.base_agent import BaseAgent, Event

CODES = ("stale", "skipped_stop", "missing_log", "live_in_paper", "resize")


class FaultsAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="faults")

    def classify(self, flags: list[str] | None = None) -> Event:
        found = [c for c in (flags or []) if c in CODES]
        return self.emit("mistake.fault", {"codes": found, "clean": not found})
