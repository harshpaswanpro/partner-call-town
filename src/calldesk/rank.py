"""Choose one topic for each partner, then put the partners in order.

A property with 2 parking complaints in 10 reviews is not surely worse than one with 15 in 100.
So each rate is pulled towards the average for that topic. Small counts are pulled hardest.
"""
from __future__ import annotations

import random
from math import lgamma

from .topics import CALL


def base_rates(rows: list[dict]) -> dict[str, float]:
    n = sum(r["learn"] for r in rows)
    return {t: sum(r[f"{t}_learn"] for r in rows) / n for t in CALL}


def _fit(rows: list[dict], topic: str, base: float, w: float) -> float:
    """Log likelihood of a beta-binomial with mean `base` and strength `w`."""
    a, b = base * w, (1 - base) * w
    fixed = lgamma(w) - lgamma(a) - lgamma(b)
    return sum(lgamma(r[f"{topic}_learn"] + a) + lgamma(r["learn"] - r[f"{topic}_learn"] + b) - lgamma(r["learn"] + w) + fixed for r in rows)


def strengths(rows: list[dict], base: dict[str, float], grid: list[int]) -> dict[str, int]:
    return {t: max(grid, key=lambda w, t=t: _fit(rows, t, base[t], w)) if base[t] else grid[-1] for t in CALL}


def plan(rows: list[dict], base: dict[str, float], strength: dict[str, int]) -> list[dict]:
    """Best topic for each property, then most expected complaints first."""
    out = []
    for r in rows:
        rate = {t: (r[f"{t}_learn"] + base[t] * strength[t]) / (r["learn"] + strength[t]) for t in CALL}
        best = max(CALL, key=lambda t: rate[t])
        out.append({"property": r["property"], "topic": best, "rate": rate[best], "expected": rate[best] * r["learn"], "row": r})
    return sorted(out, key=lambda x: (-x["expected"], x["property"]))


def orders(rows: list[dict], base: dict[str, float], strength: dict[str, int]) -> dict[str, list[tuple[dict, str]]]:
    """The planned order next to three simple habits. Each is a list of (property, topic to discuss)."""
    planned = plan(rows, base, strength)
    own = {x["property"]: x["topic"] for x in planned}
    script = max(CALL, key=lambda t: base[t])
    busy = sorted(rows, key=lambda r: (-r["learn"], r["property"]))
    worst = sorted(rows, key=lambda r: (r["score"], r["property"]))
    return {
        "planned": [(x["row"], x["topic"]) for x in planned],
        "busy_own": [(r, own[r["property"]]) for r in busy],
        "busy_script": [(r, script) for r in busy],
        "worst_script": [(r, script) for r in worst],
    }


def covered(order: list[tuple[dict, str]], calls: int) -> int:
    """Later complaints on the exact topic discussed, for the first `calls` properties."""
    return sum(r[f"{t}_later"] for r, t in order[:calls])


def spread(rows: list[dict], base: dict[str, float], strength: dict[str, int], calls: int, draws: int, seed: int) -> dict[str, dict]:
    """How much the lead of the planned order moves when the properties are redrawn."""
    rng, gaps = random.Random(seed), {"busy_own": [], "busy_script": [], "worst_script": []}
    full = orders(rows, base, strength)
    place = {k: {r["property"]: (i, r[f"{t}_later"]) for i, (r, t) in enumerate(v)} for k, v in full.items()}
    ids = [r["property"] for r in rows]
    for _ in range(draws):
        pick = rng.choices(ids, k=len(ids))
        got = {k: sum(v for _, v in sorted((p[x] for x in pick), key=lambda z: z[0])[:calls]) for k, p in place.items()}
        for k in gaps:
            gaps[k].append(got["planned"] - got[k])
    return {k: {"low": sorted(v)[int(draws * 0.025)], "high": sorted(v)[int(draws * 0.975) - 1]} for k, v in gaps.items()}
