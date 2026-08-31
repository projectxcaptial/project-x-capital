"""Project X Capital entrypoint. Paper by default."""

from __future__ import annotations

import argparse
import json
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Project X Capital")
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("meeting", help="print the 08:00 IST daily sheet")
    q = sub.add_parser("quote", help="Eyes public snapshot (paper)")
    q.add_argument("instrument", nargs="?", default="EURUSD")
    mem = sub.add_parser("memory", help="query the event store")
    mem.add_argument("--date")
    mem.add_argument("--instrument")
    mem.add_argument("--agent")
    mem.add_argument("--trade-id")
    mem.add_argument("--type")
    bt = sub.add_parser("backtest", help="paper toy-swing backtest")
    bt.add_argument("instrument", nargs="?", default="EURUSD")
    bt.add_argument("--range", dest="rng", default="3mo")
    args = parser.parse_args(argv)

    print("Project X Capital - Quantum Trading System")
    print("MODE=PAPER")

    if args.cmd == "meeting":
        from core.daily_meeting import run_daily_meeting

        print()
        print(run_daily_meeting(fetch_quotes=False))
        return 0

    if args.cmd == "quote":
        from agents.eyes import EyesAgent
        from agents.memory import MemoryAgent

        ev = EyesAgent().fetch_public(args.instrument)
        MemoryAgent().record(ev)
        print()
        print(json.dumps(ev.payload, indent=2, default=str))
        return 0 if not ev.payload.get("missing") else 2

    if args.cmd == "memory":
        from agents.memory import MemoryAgent

        rows = MemoryAgent().query(
            date=args.date,
            instrument=args.instrument,
            agent=args.agent,
            trade_id=args.trade_id,
            type=args.type,
        )
        print()
        print(json.dumps(rows, indent=2, default=str))
        return 0

    if args.cmd == "backtest":
        from core.backtest import run_backtest

        result = run_backtest(args.instrument, rng=args.rng)
        print()
        print(json.dumps(result, indent=2, default=str))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
