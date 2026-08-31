"""Memory — append-only event store. Kafka is the target bus; JSONL until then."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
import json

from agents.base_agent import BaseAgent, Event

IST = timezone(timedelta(hours=5, minutes=30))
DEFAULT_LOG = Path(__file__).resolve().parents[1] / "data" / "events.jsonl"


class MemoryAgent(BaseAgent):
    def __init__(self, path: str | Path | None = None) -> None:
        super().__init__(agent_id="memory")
        self.path = Path(path or DEFAULT_LOG)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._seq = self._count()

    def record(self, event: Event | dict[str, Any], trade_id: str | None = None) -> dict[str, Any]:
        if isinstance(event, Event):
            kind, source, payload = event.type, event.source, dict(event.payload)
        else:
            kind = str(event.get("type") or "unknown")
            source = str(event.get("source") or "unknown")
            payload = dict(event.get("payload") or event)
        self._seq += 1
        row = {
            "id": f"EVT-{self._seq:06d}",
            "ts_ist": datetime.now(tz=IST).strftime("%Y-%m-%d %H:%M:%S IST"),
            "type": kind,
            "source": source,
            "trade_id": trade_id or payload.get("trade_id"),
            "instrument": (payload.get("instrument") or "").upper() or None,
            "payload": payload,
        }
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, default=str) + "\n")
        self.score(0.01)
        return row

    def query(
        self,
        *,
        date: str | None = None,
        instrument: str | None = None,
        agent: str | None = None,
        trade_id: str | None = None,
        type: str | None = None,
    ) -> list[dict[str, Any]]:
        inst = instrument.upper() if instrument else None
        out = []
        for row in self._read():
            if date and not str(row.get("ts_ist", "")).startswith(date):
                continue
            if inst and row.get("instrument") != inst:
                continue
            if agent and row.get("source") != agent:
                continue
            if trade_id and row.get("trade_id") != trade_id:
                continue
            if type and row.get("type") != type:
                continue
            out.append(row)
        return out

    def open_positions(self) -> list[str]:
        open_ids: dict[str, str] = {}
        for row in self._read():
            tid = row.get("trade_id")
            if not tid:
                continue
            if row.get("type") in {"execution.ticket", "execution.fill"}:
                inst = row.get("instrument") or "?"
                open_ids[tid] = f"{tid} {inst}"
            if row.get("type") in {"execution.close", "execution.flatten", "risk.kill"}:
                open_ids.pop(tid, None)
        return list(open_ids.values()) or []

    def closed_on(self, date: str) -> list[str]:
        lines = []
        for row in self.query(date=date, type="execution.close"):
            tid = row.get("trade_id") or row["id"]
            inst = row.get("instrument") or "?"
            r_mult = (row.get("payload") or {}).get("r")
            lines.append(f"{tid} {inst} R={r_mult}")
        return lines

    def _count(self) -> int:
        return len(self._read())

    def _read(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        rows = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                self.score(-0.05)
        return rows
