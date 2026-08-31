"""08:00 IST runner — Governance chairs, Risk supplies the book."""

from __future__ import annotations

from agents.eyes import EyesAgent
from agents.governance import GovernanceAgent
from agents.risk import RiskAgent


def run_daily_meeting(
    instruments: tuple[str, ...] | None = None,
    fetch_quotes: bool = False,
) -> str:
    risk = RiskAgent()
    eyes = EyesAgent()
    gov = GovernanceAgent()
    pairs = instruments or tuple(risk.universe)
    if fetch_quotes:
        for inst in pairs:
            eyes.fetch_public(inst)
    ev = gov.daily_meeting(
        risk,
        calendar=eyes.calendar,
        plan=[f"{pairs[0]} watch only — no ticket without stop"] if pairs else ["none"],
        reputation={"eyes": eyes.reputation, "risk": risk.reputation, "governance": gov.reputation},
    )
    return ev.payload["text"]
