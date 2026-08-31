"""Factors — named scores only. No anonymous blob."""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent, Event
from core.factor_select import HOUSE, combine, default_weights, score_window


class FactorsAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="factors")
        self.weights = default_weights()
        self.closes: dict[str, list[float]] = {}

    def ingest_close(self, instrument: str, close: float) -> None:
        inst = instrument.upper()
        self.closes.setdefault(inst, []).append(float(close))
        self.closes[inst] = self.closes[inst][-60:]

    def score_instrument(self, snapshot: dict[str, Any] | None) -> Event:
        names = HOUSE
        if not snapshot or snapshot.get("last") is None:
            return self.emit(
                "factors.score",
                {"instrument": None, "factors": {n: None for n in names}, "rank": None},
            )
        inst = str(snapshot.get("instrument") or "").upper()
        self.ingest_close(inst, float(snapshot["last"]))
        raw = score_window(self.closes.get(inst, []))
        combined, used = combine(raw, self.weights)
        return self.emit(
            "factors.score",
            {
                "instrument": inst,
                "factors": raw,
                "weights": dict(self.weights),
                "used": used,
                "combined": combined,
                "rank": None if combined is None else ("long" if combined > 0 else "short" if combined < 0 else "flat"),
            },
        )
