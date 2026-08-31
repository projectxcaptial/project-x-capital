"""08:00 IST runner — all ten agents attend. Governance chairs."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from agents.roster import assemble, board
from agents.risk import RiskAgent

IST = timezone(timedelta(hours=5, minutes=30))


def run_daily_meeting(
    instruments: tuple[str, ...] | None = None,
    fetch_quotes: bool = False,
) -> str:
    agents = assemble()
    risk = agents["risk"]
    assert isinstance(risk, RiskAgent)
    eyes = agents["eyes"]
    gov = agents["governance"]
    memory = agents["memory"]
    reputation = agents["reputation"]
    teacher = agents["teacher"]
    pairs = instruments or tuple(risk.universe)
    if fetch_quotes:
        for inst in pairs:
            snap = eyes.fetch_public(inst)
            memory.record(snap)
    yesterday = (datetime.now(tz=IST) - timedelta(days=1)).strftime("%Y-%m-%d")
    closed = memory.closed_on(yesterday)
    teacher.after_close([])
    rep_ev = reputation.snapshot(agents)
    memory.record(rep_ev)
    ev = gov.daily_meeting(
        risk,
        calendar=eyes.calendar,
        plan=[f"{pairs[0]} watch only — no ticket without stop"] if pairs else ["none"],
        open_positions=memory.open_positions() or None,
        closed_yd=closed or None,
        reputation=board(agents),
    )
    memory.record(ev)
    return ev.payload["text"]
