"""Paper backtest harness. Toy swing rule only — not the factor book."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from urllib.parse import quote
from urllib.request import Request, urlopen
import json
import subprocess

from agents.execution import ExecutionAgent
from agents.memory import MemoryAgent
from agents.risk import RiskAgent

YAHOO = "https://query2.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&range={rng}"
SYMBOLS = {"EURUSD": "EURUSD=X", "GBPUSD": "GBPUSD=X"}


def fetch_daily(instrument: str, rng: str = "3mo") -> list[dict[str, Any]]:
    yahoo = SYMBOLS.get(instrument.upper())
    if not yahoo:
        raise ValueError(f"unsupported instrument {instrument}")
    url = YAHOO.format(symbol=quote(yahoo), rng=rng)
    raw = None
    try:
        req = Request(url, headers={"User-Agent": "Mozilla/5.0 project-x-capital-backtest/1.0"})
        with urlopen(req, timeout=15) as resp:
            raw = json.loads(resp.read().decode())
    except Exception:
        blob = subprocess.check_output(["curl", "-sS", "-A", "Mozilla/5.0", "-m", "20", url], timeout=25)
        raw = json.loads(blob.decode())
    result = raw["chart"]["result"][0]
    ts = result.get("timestamp") or []
    q = (result.get("indicators") or {}).get("quote", [{}])[0]
    rows = []
    for i, t in enumerate(ts):
        o, h, l, c = q["open"][i], q["high"][i], q["low"][i], q["close"][i]
        if None in (o, h, l, c):
            continue
        rows.append(
            {
                "date": datetime.fromtimestamp(t, tz=timezone.utc).strftime("%Y-%m-%d"),
                "open": float(o),
                "high": float(h),
                "low": float(l),
                "close": float(c),
            }
        )
    return rows


def _toy_setup(prev: dict[str, Any], today: dict[str, Any], instrument: str) -> dict[str, Any] | None:
    """Prior-day direction, enter today open, stop at prior extreme. Pipeline probe only."""
    side = "LONG" if prev["close"] >= prev["open"] else "SHORT"
    entry = today["open"]
    stop = prev["low"] if side == "LONG" else prev["high"]
    if side == "LONG" and stop >= entry:
        return None
    if side == "SHORT" and stop <= entry:
        return None
    return {
        "instrument": instrument,
        "style": "swing",
        "side": side,
        "entry": entry,
        "stop": stop,
        "date": today["date"],
    }


def _exit_px(setup: dict[str, Any], bar: dict[str, Any]) -> tuple[float, str]:
    side = setup["side"]
    stop = setup["stop"]
    if side == "LONG":
        if bar["low"] <= stop:
            return stop, "stop"
        return bar["close"], "close"
    if bar["high"] >= stop:
        return stop, "stop"
    return bar["close"], "close"


def run_backtest(instrument: str = "EURUSD", rng: str = "3mo") -> dict[str, Any]:
    instrument = instrument.upper()
    bars = fetch_daily(instrument, rng=rng)
    risk = RiskAgent()
    execution = ExecutionAgent()
    memory = MemoryAgent()
    start_equity = risk.equity
    trades: list[dict[str, Any]] = []
    vetoes = 0
    week_key = None
    week_start_eq = start_equity

    for i in range(1, len(bars)):
        prev, today = bars[i - 1], bars[i]
        iso_week = today["date"][:8] + str(datetime.strptime(today["date"], "%Y-%m-%d").isocalendar()[1])
        if iso_week != week_key:
            week_key = iso_week
            week_start_eq = risk.equity
            risk.week_loss_pct = 0.0
        risk.day_loss_pct = 0.0
        setup = _toy_setup(prev, today, instrument)
        if not setup:
            continue
        reviewed = risk.review(setup, session_mode="paper")
        memory.record(reviewed, trade_id=f"BT-{today['date']}")
        if reviewed.type != "risk.pass":
            vetoes += 1
            continue
        ticket = execution.ticket(reviewed, session_mode="paper")
        ticket.payload["side"] = setup["side"]
        ticket.payload["entry"] = setup["entry"]
        ticket.payload["stop"] = setup["stop"]
        ticket.payload["instrument"] = instrument
        memory.record(ticket, trade_id=f"BT-{today['date']}")
        exit_px, reason = _exit_px(setup, today)
        units = float(reviewed.payload["size_units"])
        sign = 1.0 if setup["side"] == "LONG" else -1.0
        pnl = units * (exit_px - setup["entry"]) * sign
        r_mult = pnl / reviewed.payload["risk_usd"] if reviewed.payload["risk_usd"] else 0.0
        risk.mark_equity(risk.equity + pnl)
        if pnl < 0:
            risk.day_loss_pct = min(risk.daily_cap, abs(pnl) / max(risk.equity - pnl, 1e-9))
            lost = week_start_eq - risk.equity
            risk.week_loss_pct = max(0.0, lost / week_start_eq) if week_start_eq else 0.0
        close_ev = execution.emit(
            "execution.close",
            {
                "instrument": instrument,
                "side": setup["side"],
                "entry": setup["entry"],
                "exit": exit_px,
                "reason": reason,
                "pnl": round(pnl, 6),
                "r": round(r_mult, 4),
                "trade_id": f"BT-{today['date']}",
            },
        )
        memory.record(close_ev, trade_id=f"BT-{today['date']}")
        trades.append(close_ev.payload)
        if risk.kill_latched:
            break

    wins = sum(1 for t in trades if t["pnl"] > 0)
    losses = sum(1 for t in trades if t["pnl"] < 0)
    pnl_sum = sum(t["pnl"] for t in trades)
    return {
        "mode": "PAPER",
        "rule": "TOY_SWING prior-day direction, 1-bar hold — not factor alpha",
        "instrument": instrument,
        "bars": len(bars),
        "trades": len(trades),
        "wins": wins,
        "losses": losses,
        "vetoes": vetoes,
        "start_equity": start_equity,
        "end_equity": round(risk.equity, 4),
        "pnl": round(pnl_sum, 4),
        "return_pct": round((risk.equity / start_equity - 1) * 100, 4) if start_equity else 0.0,
        "max_dd_pct": round(risk.drawdown() * 100, 4),
        "kill": "TRIPPED" if risk.kill_latched else "OK",
        "last_trades": trades[-8:],
    }
