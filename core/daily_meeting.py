"""08:00 IST runner — Governance chairs, Risk supplies the book, Memory logs it."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from agents.eyes import EyesAgent
from agents.governance import GovernanceAgent
from agents.memory import MemoryAgent
from agents.risk import RiskAgent

IST = timezone(timedelta(hours=5, minutes=30))


def run_daily_meeting(
    instruments: tuple[str, ...] | None = None,
    fetch_quotes: bool = False,
) -> str:
    risk = RiskAgent()
    eyes = EyesAgent()
    gov = GovernanceAgent()
    memory = MemoryAgent()
    pairs = instruments or tuple(risk.universe)
    if fetch_quotes:
        for inst in pairs:
            snap = eyes.fetch_public(inst)
            memory.record(snap)
    today = datetime.now(tz=IST).strftime("%Y-%m-%d")
    yesterday = (datetime.now(tz=IST) - timedelta(days=1)).strftime("%Y-%m-%d")
    ev = gov.daily_meeting(
        risk,
        calendar=eyes.calendar,
        plan=[f"{pairs[0]} watch only — no ticket without stop"] if pairs else ["none"],
        open_positions=memory.open_positions() or None,
        closed_yd=memory.closed_on(yesterday) or None,
        reputation={
            "eyes": eyes.reputation,
            "risk": risk.reputation,
            "governance": gov.reputation,
            "memory": memory.reputation,
        },
    )
    memory.record(ev)
    _ = today
    return ev.payload["text"]
