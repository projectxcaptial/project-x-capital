"""Eyes — quotes, session clock, calendar. Never sizes or routes."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import quote
from urllib.request import Request, urlopen
import json

from agents.base_agent import BaseAgent, Event

IST = timezone(timedelta(hours=5, minutes=30))
YAHOO_CHART = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1m&range=1d"
SYMBOLS = {"EURUSD": "EURUSD=X", "GBPUSD": "GBPUSD=X"}


def _session_label(now_utc: datetime) -> str:
    h = now_utc.hour
    bits = []
    if 21 <= h or h < 6:
        bits.append("sydney")
    if 0 <= h < 9:
        bits.append("tokyo")
    if 7 <= h < 16:
        bits.append("london")
    if 12 <= h < 21:
        bits.append("newyork")
    return "+".join(bits) if bits else "quiet"


class EyesAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__(agent_id="eyes")
        self.calendar: list[dict[str, Any]] = []
        self.last_snapshot: dict[str, Any] | None = None

    def ingest_calendar(self, events: list[dict[str, Any]]) -> None:
        self.calendar = list(events)

    def snapshot(
        self,
        instrument: str,
        last: float | None = None,
        bid: float | None = None,
        ask: float | None = None,
        session_low: float | None = None,
        session_high: float | None = None,
        ts: datetime | None = None,
    ) -> Event:
        instrument = instrument.upper()
        now_ist = (ts or datetime.now(tz=IST)).astimezone(IST)
        now_utc = now_ist.astimezone(timezone.utc)
        spread = None
        if bid is not None and ask is not None:
            spread = round(ask - bid, 6)
        missing = []
        if last is None:
            missing.append("last")
        upcoming = self._upcoming(now_ist)
        payload = {
            "instrument": instrument,
            "last": last,
            "bid": bid,
            "ask": ask,
            "spread": spread,
            "session_low": session_low,
            "session_high": session_high,
            "session": _session_label(now_utc),
            "ts_ist": now_ist.strftime("%Y-%m-%d %H:%M:%S IST"),
            "calendar_24h": upcoming,
            "missing": missing,
        }
        self.last_snapshot = payload
        if missing:
            self.score(-0.1)
        else:
            self.score(0.05)
        return self.emit("eyes.snapshot", payload)

    def fetch_public(self, instrument: str, timeout: float = 8.0) -> Event:
        """Paper-only public quote. No broker key. Fails closed into missing fields."""
        instrument = instrument.upper()
        yahoo = SYMBOLS.get(instrument)
        if not yahoo:
            return self.snapshot(instrument)
        url = YAHOO_CHART.format(symbol=quote(yahoo))
        try:
            req = Request(url, headers={"User-Agent": "project-x-capital-eyes/1.0"})
            with urlopen(req, timeout=timeout) as resp:
                raw = json.loads(resp.read().decode())
            result = raw["chart"]["result"][0]
            meta = result.get("meta") or {}
            last = meta.get("regularMarketPrice")
            bid = last
            ask = last
            lows = (result.get("indicators") or {}).get("quote", [{}])[0].get("low") or []
            highs = (result.get("indicators") or {}).get("quote", [{}])[0].get("high") or []
            session_low = min((x for x in lows if x is not None), default=None)
            session_high = max((x for x in highs if x is not None), default=None)
            return self.snapshot(
                instrument,
                last=last,
                bid=bid,
                ask=ask,
                session_low=session_low,
                session_high=session_high,
            )
        except Exception as exc:
            ev = self.snapshot(instrument)
            ev.payload["missing"].append("fetch")
            ev.payload["error"] = str(exc)
            self.score(-0.2)
            return ev

    def _upcoming(self, now_ist: datetime) -> list[dict[str, Any]]:
        horizon = now_ist + timedelta(hours=24)
        out = []
        for ev in self.calendar:
            when = ev.get("ts_ist")
            if not when:
                continue
            try:
                ts = datetime.strptime(when, "%Y-%m-%d %H:%M IST").replace(tzinfo=IST)
            except ValueError:
                continue
            if now_ist <= ts <= horizon:
                out.append(ev)
        return out
