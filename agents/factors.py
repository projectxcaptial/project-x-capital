"""Factors — named scores only. No anonymous blob."""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent, Event


class FactorsAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="factors")

    def score_instrument(self, snapshot: dict[str, Any] | None) -> Event:
        names = ("carry", "momentum", "mean_reversion", "session", "event")
        if not snapshot or snapshot.get("last") is None:
            return self.emit(
                "factors.score",
                {"instrument": None, "factors": {n: None for n in names}, "rank": None},
            )
        return self.emit(
            "factors.score",
            {
                "instrument": snapshot.get("instrument"),
                "factors": {n: None for n in names},
                "rank": None,
                "note": "weights wait for Teacher + closed trades",
            },
        )
