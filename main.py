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
    args = parser.parse_args(argv)

    print("Project X Capital - Quantum Trading System")
    print("10 AI Agents | Factor Investing | RL Optimized | MODE=PAPER")

    if args.cmd == "meeting":
        from core.daily_meeting import run_daily_meeting

        print()
        print(run_daily_meeting(fetch_quotes=False))
        return 0

    if args.cmd == "quote":
        from agents.eyes import EyesAgent

        ev = EyesAgent().fetch_public(args.instrument)
        print()
        print(json.dumps(ev.payload, indent=2, default=str))
        return 0 if not ev.payload.get("missing") else 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
