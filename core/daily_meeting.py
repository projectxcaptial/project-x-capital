"""08:00 IST runner — full firm attends. Faults feed Reputation before the sheet."""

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
    memory.record(agents["platform"].check())
    memory.record(agents["dataeng"].check(eyes.last_snapshot))
    memory.record(agents["qa"].check(present))
    memory.record(agents["people"].attendance(present))
    yesterday = (datetime.now(tz=IST) - timedelta(days=1)).strftime("%Y-%m-%d")
    closed = memory.closed_on(yesterday)
    recent = memory.query(date=yesterday)
    autopsy = agents["autopsy"].review(recent)
    memory.record(autopsy)
    faults = agents["faults"].scan(recent)
    memory.record(faults)
    applied = agents["reputation"].apply_faults(agents, faults)
    memory.record(applied)
    conduct_flags = [{"code": c} for c in faults.payload.get("codes") or []]
    memory.record(agents["conduct"].review(conduct_flags))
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
