"""08:00 IST runner — full firm attends. Governance chairs."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from agents.risk import RiskAgent
from agents.roster import assemble, board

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
    present = list(agents.keys())
    agents["platform"].check()
    agents["dataeng"].check(eyes.last_snapshot)
    agents["qa"].check(present)
    agents["people"].attendance(present)
    agents["conduct"].review([])
    yesterday = (datetime.now(tz=IST) - timedelta(days=1)).strftime("%Y-%m-%d")
    closed = memory.closed_on(yesterday)
    recent = memory.query(date=yesterday)
    autopsy = agents["autopsy"].review(recent)
    faults = agents["faults"].classify([])
    agents["playbook"].add(
        "no new lesson" if not autopsy.payload.get("cases") else "see autopsy",
        source={"autopsy": autopsy.payload, "faults": faults.payload},
    )
    agents["teacher"].after_close([])
    if fetch_quotes:
        for inst in instruments or tuple(risk.universe):
            snap = eyes.fetch_public(inst)
            memory.record(snap)
    pairs = instruments or tuple(risk.universe)
    memory.record(agents["reputation"].snapshot(agents))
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
