"""Mistake Analysis — Fault taxonomy. Feeds Reputation. Does not vote entries."""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent, Event

CODES = ("stale", "skipped_stop", "missing_log", "live_in_paper", "resize")


class FaultsAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="faults")

    def classify(self, flags: list[str] | None = None) -> Event:
        found = [c for c in (flags or []) if c in CODES]
        return self.emit("mistake.fault", {"codes": found, "clean": not found})

    def scan(self, rows: list[dict[str, Any]] | None = None) -> Event:
        """Infer process faults from Memory rows. No PnL."""
        found: list[str] = []
        rows = rows or []
        logged_types = {r.get("type") for r in rows}
        for row in rows:
            kind = row.get("type")
            payload = row.get("payload") or {}
            if kind == "eyes.snapshot" and payload.get("missing"):
                found.append("stale")
            if kind == "eng.data" and payload.get("stale"):
                found.append("stale")
            if kind == "execution.ticket" and not payload.get("stop"):
                found.append("skipped_stop")
            if kind == "execution.error" and payload.get("reason") == "live not authorized":
                found.append("live_in_paper")
            if kind in {"execution.ticket", "execution.fill"} and payload.get("resized"):
                found.append("resize")
        if "risk.pass" in logged_types and "execution.ticket" not in logged_types:
            found.append("missing_log")
        ordered = [c for c in CODES if c in found]
        ev = self.classify(ordered)
        if ev.payload["clean"]:
            self.score(0.02)
        return ev
