"""Factor selection protocol for PXC. Named factors only. No look-ahead."""

from __future__ import annotations

from statistics import mean, pstdev
from typing import Any

HOUSE = (
    "carry",
    "momentum",
    "mean_reversion",
    "session",
    "event",
)

CLUSTER_PICK = {
    "trend": "momentum",
    "reversion": "mean_reversion",
    "micro": None,
}

MIN_BARS = 25


def _z(xs: list[float]) -> float:
    if len(xs) < 3:
        return 0.0
    s = pstdev(xs)
    if s == 0:
        return 0.0
    return (xs[-1] - mean(xs)) / s


def score_window(closes: list[float], highs: list[float] | None = None, lows: list[float] | None = None) -> dict[str, float | None]:
    """Signed scores: positive = lean long the quote (EURUSD long euro)."""
    n = len(closes)
    out: dict[str, float | None] = {k: None for k in HOUSE}
    if n < MIN_BARS:
        return out
    out["momentum"] = closes[-1] / closes[-21] - 1
    out["mean_reversion"] = -_z(closes[-20:])
    out["carry"] = None
    out["session"] = None
    out["event"] = None
    return out


def combine(scores: dict[str, float | None], weights: dict[str, float]) -> tuple[float | None, dict[str, float]]:
    used = {}
    num = 0.0
    den = 0.0
    for name in HOUSE:
        w = float(weights.get(name, 0.0))
        v = scores.get(name)
        if w <= 0 or v is None:
            continue
        used[name] = w
        num += w * v
        den += w
    if den <= 0:
        return None, used
    return num / den, used


def default_weights() -> dict[str, float]:
    """Prior: equal on computable named factors. Missing feeds stay 0."""
    return {
        "carry": 0.0,
        "momentum": 0.5,
        "mean_reversion": 0.5,
        "session": 0.0,
        "event": 0.0,
    }


def shrink(current: dict[str, float], proposed: dict[str, float], step: float = 0.05) -> dict[str, float]:
    """Teacher step. Small. Never mid-ticket."""
    out = dict(current)
    for k in HOUSE:
        cur = float(current.get(k, 0.0))
        tgt = float(proposed.get(k, cur))
        out[k] = cur + max(-step, min(step, tgt - cur))
    s = sum(max(0.0, out[k]) for k in HOUSE)
    if s <= 0:
        return default_weights()
    return {k: max(0.0, out[k]) / s for k in HOUSE}


def selection_notes() -> list[str]:
    return [
        "Universe is two FX pairs — treat as time-series factors, not a 500-name cross-section.",
        "Require an economic prior before a statistical IC.",
        "Keep one name per correlation cluster. Momentum and 20d range-location are the same cluster.",
        "Carry, session, event stay named and weight 0 until DataEng has the feed.",
        "1y daily IC on EURUSD/GBPUSD is noise-dominated. Do not promote a factor from one sample.",
        "Teacher may shrink weights after closes. Risk still sizes. Factors never override a stop.",
    ]
