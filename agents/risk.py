"""Risk agent — sole sizer. Vetoes before any ticket is spoken."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from agents.base_agent import BaseAgent, Event

STYLE_MAX = {
    "scalp": 0.004,
    "intraday": 0.007,
    "swing": 0.010,
    "longterm": 0.010,
}

UNIVERSE_DEFAULT = ("EURUSD", "GBPUSD")


def _load_config(path: str | Path | None = None) -> dict[str, Any]:
    cfg_path = Path(path or Path(__file__).resolve().parents[1] / "config" / "config.yaml")
    if not cfg_path.exists():
        return {}
    with cfg_path.open() as fh:
        return yaml.safe_load(fh) or {}


class RiskAgent(BaseAgent):
    def __init__(self, config_path: str | Path | None = None) -> None:
        super().__init__(agent_id="risk")
        cfg = _load_config(config_path)
        account = cfg.get("account") or {}
        risk = cfg.get("risk") or {}
        self.equity = float(account.get("starting_balance", 1000.0))
        self.peak = self.equity
        self.currency = account.get("currency", "USD")
        self.mode = (account.get("mode") or "paper").lower()
        self.per_trade = float(risk.get("per_trade", 0.01))
        self.daily_cap = float(risk.get("daily", 0.02))
        self.weekly_cap = float(risk.get("weekly", 0.05))
        self.kill = float(risk.get("kill", 0.05))
        self.universe = tuple(cfg.get("universe") or UNIVERSE_DEFAULT)
        self.day_loss_pct = 0.0
        self.week_loss_pct = 0.0
        self.kill_latched = False

    def mark_equity(self, equity: float) -> None:
        self.equity = float(equity)
        if self.equity > self.peak:
            self.peak = self.equity
        dd = self.drawdown()
        if dd >= self.kill:
            self.kill_latched = True

    def drawdown(self) -> float:
        if self.peak <= 0:
            return 0.0
        return max(0.0, (self.peak - self.equity) / self.peak)

    def rearm(self, authorized: bool) -> bool:
        if not authorized:
            return False
        self.kill_latched = False
        self.peak = self.equity
        return True

    def review(self, setup: dict[str, Any], session_mode: str = "paper") -> Event:
        """Return a PASS event with size, or a VETO event. Never resizes after PASS."""
        decision = self._decide(setup, session_mode=session_mode)
        kind = "risk.pass" if decision["ok"] else "risk.veto"
        return self.emit(kind, decision)

    def _decide(self, setup: dict[str, Any], session_mode: str) -> dict[str, Any]:
        instrument = str(setup.get("instrument") or "").upper()
        style = str(setup.get("style") or "").lower().replace("-", "").replace("_", "")
        entry = setup.get("entry")
        stop = setup.get("stop")
        requested_r = setup.get("risk_pct")

        if session_mode.lower() == "design":
            return {"ok": False, "veto": "design mode — no orders"}
        if session_mode.lower() == "live" and self.mode != "live":
            return {"ok": False, "veto": "live not authorized"}
        if self.kill_latched or self.drawdown() >= self.kill:
            self.kill_latched = True
            return {"ok": False, "veto": "kill switch", "dd_pct": round(self.drawdown() * 100, 4)}
        if self.day_loss_pct >= self.daily_cap:
            return {"ok": False, "veto": "daily cap"}
        if self.week_loss_pct >= self.weekly_cap:
            return {"ok": False, "veto": "weekly cap"}
        if instrument not in self.universe:
            return {"ok": False, "veto": f"instrument {instrument} outside universe"}
        if style not in STYLE_MAX:
            return {"ok": False, "veto": f"unknown style {style}"}
        try:
            entry_f = float(entry)
            stop_f = float(stop)
        except (TypeError, ValueError):
            return {"ok": False, "veto": "entry or stop missing"}
        if entry_f == stop_f:
            return {"ok": False, "veto": "stop equals entry"}
        side = str(setup.get("side") or "").upper()
        if side == "LONG" and stop_f >= entry_f:
            return {"ok": False, "veto": "inverted stop"}
        if side == "SHORT" and stop_f <= entry_f:
            return {"ok": False, "veto": "inverted stop"}

        r = STYLE_MAX[style] if requested_r is None else float(requested_r)
        r = min(r, STYLE_MAX[style], self.per_trade)
        if r <= 0:
            return {"ok": False, "veto": "non-positive risk"}

        stop_distance = abs(entry_f - stop_f)
        dollar_risk = self.equity * r
        units = dollar_risk / stop_distance
        return {
            "ok": True,
            "instrument": instrument,
            "style": style,
            "equity": self.equity,
            "risk_pct": r,
            "risk_usd": round(dollar_risk, 6),
            "stop_distance": stop_distance,
            "size_units": round(units, 6),
            "dd_pct": round(self.drawdown() * 100, 4),
            "kill": "OK",
            "note": "size_units is raw price-unit size; convert to lots only with a stated pip value",
        }
