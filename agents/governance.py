"""Governance — chairs 08:00 IST, records vetoes, re-arms only with founder."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from agents.base_agent import BaseAgent, Event
from agents.risk import RiskAgent
from agents.roster import ROSTER

IST = timezone(timedelta(hours=5, minutes=30))
LABEL = {
    "eyes": "Eyes",
    "macro": "Macro",
    "factors": "Factors",
    "teacher": "Teacher",
    "strategist": "Strategist",
    "risk": "Risk",
    "execution": "Execution",
    "memory": "Memory",
    "reputation": "Reputation",
    "governance": "Governance",
}


class GovernanceAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="governance")

    def daily_meeting(
        self,
        risk: RiskAgent,
        *,
        calendar: list[dict[str, Any]] | None = None,
        plan: list[str] | None = None,
        open_positions: list[str] | None = None,
        closed_yd: list[str] | None = None,
        reputation: dict[str, float] | None = None,
        now: datetime | None = None,
    ) -> Event:
        now_ist = (now or datetime.now(tz=IST)).astimezone(IST)
        dd = risk.drawdown()
        kill = "TRIPPED" if risk.kill_latched or dd >= risk.kill else "OK"
        day_usd = -risk.day_loss_pct * risk.equity
        week_usd = -risk.week_loss_pct * risk.equity
        cal = calendar if calendar is not None else []
        plans = (plan or [])[:3]
        while len(plans) < 3:
            plans.append("none")
        raw = reputation or {}
        board = {name: float(raw.get(name, 0.0)) for name in ROSTER}
        rep_line = " ".join(f"{LABEL[name]}={board[name]:.2f}" for name in ROSTER)
        attending = " ".join(LABEL[name] for name in ROSTER)
        halt = kill == "TRIPPED" or risk.day_loss_pct >= risk.daily_cap or risk.week_loss_pct >= risk.weekly_cap
        text = (
            f"PXC DAILY 08:00 IST  {now_ist.strftime('%Y-%m-%d')}\n"
            f"MODE: {risk.mode.upper()}\n"
            f"EQUITY: {risk.equity:.2f}  PEAK: {risk.peak:.2f}  "
            f"DD: {dd * 100:.2f}%  KILL: {kill}\n"
            f"DAY_PNL: {day_usd:.2f} ({risk.day_loss_pct * 100:.2f}% / {risk.daily_cap * 100:.2f}% cap)\n"
            f"WEEK_PNL: {week_usd:.2f} ({risk.week_loss_pct * 100:.2f}% / {risk.weekly_cap * 100:.2f}% cap)\n"
            f"OPEN: {', '.join(open_positions) if open_positions else 'none'}\n"
            f"CLOSED_YD: {', '.join(closed_yd) if closed_yd else 'none'}\n"
            f"ATTENDING: {attending}\n"
            f"REPUTATION: {rep_line}\n"
            f"CALENDAR: {cal if cal else 'MISSING'}\n"
            f"PLAN: 1) {plans[0]}  2) {plans[1]}  3) {plans[2]}\n"
            f"STATUS: {'HALT' if halt else 'CONTINUE'}"
        )
        return self.emit(
            "governance.daily",
            {
                "text": text,
                "status": "HALT" if halt else "CONTINUE",
                "kill": kill,
                "attending": list(ROSTER),
                "reputation": board,
            },
        )

    def rearm(self, risk: RiskAgent, founder_authorized: bool) -> Event:
        ok = risk.rearm(founder_authorized)
        return self.emit(
            "governance.rearm",
            {"ok": ok, "kill_latched": risk.kill_latched},
        )
