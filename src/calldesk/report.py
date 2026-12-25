"""Work everything out once and write the results, the charts, the page and a sample call list."""
from __future__ import annotations

import csv
import json
import random
from importlib import resources
from pathlib import Path

import yaml

from . import rank, store
from .scripts import SCRIPTS
from .topics import CALL, TOPICS


def load(root: Path) -> dict:
    return yaml.safe_load((root / "config.yml").read_text(encoding="utf8"))


def prepare(root: Path, reviews: Path) -> dict:
    """Read the official review file and keep only counts."""
    cfg = load(root)
    db = store.read_reviews(reviews, cfg["split_month"])
    store.write_rows(root / "data/properties.csv", store.properties(db, cfg["seed"]))
    store.write_rows(root / "data/topics.csv", store.topic_table(db))
    tot = store.totals(db)
    (root / "data/totals.json").write_text(json.dumps(tot, indent=1) + "\n", encoding="utf8", newline="\n")
    return tot


def eligible(rows: list[dict], cfg: dict) -> list[dict]:
    return [r for r in rows if r["learn"] >= cfg["min_learn"] and r["later"] >= cfg["min_check"]]


def _csv(path: Path) -> list[dict]:
    with open(path, encoding="utf8", newline="") as fh:
        return list(csv.DictReader(fh))


def summary(root: Path) -> tuple[dict, list[dict]]:
    cfg = load(root)
    rows = eligible(store.load_properties(root / "data/properties.csv"), cfg)
    base = rank.base_rates(rows)
    strength = rank.strengths(rows, base, cfg["strengths"])
    order = rank.orders(rows, base, strength)
    everyone = len(rows)
    out = {
        "totals": json.loads((root / "data/totals.json").read_text(encoding="utf8")),
        "topics": [{"topic": t["topic"], "name": TOPICS[t["topic"]][0], "fix": TOPICS[t["topic"]][1], "mentions": int(t["mentions"]), "share": round(int(t["mentions"]) / int(t["reviews"]), 5),
                    "score_with": float(t["score_with"]), "score_without": float(t["score_without"])} for t in _csv(root / "data/topics.csv")],
        "checked_properties": everyone, "later_complaints": sum(r[f"{t}_later"] for r in rows for t in CALL),
        "base": {t: round(v, 6) for t, v in base.items()}, "strength": strength, "script": max(CALL, key=lambda t: base[t]),
        "one_topic_each": {k: rank.covered(order[k], everyone) for k in ("planned", "busy_script")},
        "covered": {str(c): {k: rank.covered(v, c) for k, v in order.items()} for c in cfg["capacities"]},
        "lead_at_100": rank.spread(rows, base, strength, 100, cfg["bootstrap"], cfg["seed"]),
        "hand_check": {"tagged": sum(int(r["read"]) for r in _csv(root / "data/hand_check.csv") if r["topic"] != "not_tagged"),
                       "right": sum(int(r["right"]) for r in _csv(root / "data/hand_check.csv") if r["topic"] != "not_tagged"),
                       "untagged": next(int(r["read"]) for r in _csv(root / "data/hand_check.csv") if r["topic"] == "not_tagged"),
                       "missed": next(int(r["read"]) - int(r["right"]) for r in _csv(root / "data/hand_check.csv") if r["topic"] == "not_tagged")},
    }
    return out, rows


def towns(rows: list[dict], cfg: dict) -> dict[str, list[int]]:
    """A random street plan for the world and for each country with enough properties to choose from."""
    size, groups = cfg["town"]["houses"], {"All countries": list(range(len(rows)))}
    for i, r in enumerate(rows):
        groups.setdefault(r["country"], []).append(i)
    rng = random.Random(cfg["seed"])
    return {k: sorted(rng.sample(v, min(size, len(v)))) for k, v in sorted(groups.items(), key=lambda g: (-len(g[1]), g[0])) if len(v) >= 25}


def page(s: dict, rows: list[dict], cfg: dict) -> str:
    html = resources.files("calldesk").joinpath("site.html").read_text(encoding="utf8")
    if "/*DATA*/null" not in html:
        raise ValueError("the page has no place for the data")
    kinds, places = sorted({r["kind"] for r in rows}), sorted({r["country"] for r in rows})
    small = [[int(r["property"][1:]), places.index(r["country"]), kinds.index(r["kind"]), r["learn"], r["later"], r["score"], *(r[f"{t}_{w}"] for w in ("learn", "later") for t in CALL)] for r in rows]
    data = {"s": s, "call": CALL, "names": {t: TOPICS[t][0] for t in CALL}, "scripts": SCRIPTS, "kinds": kinds, "places": places, "rows": small, "towns": towns(rows, cfg), "calls": cfg["town"]["calls"]}
    return html.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))


def write(root: Path) -> dict:
    from . import chart, tracker
    cfg = load(root)
    s, rows = summary(root)
    for d in ("reports", "docs", "assets"):
        (root / d).mkdir(exist_ok=True)
    (root / "reports/summary.json").write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n", encoding="utf8", newline="\n")
    (root / "docs/index.html").write_text(page(s, rows, cfg), encoding="utf8", newline="\n")
    chart.draw(s, root / "assets/calls.png")
    tracker.write(rank.plan(rows, rank.base_rates(rows), s["strength"])[:100], root / "playbook/call_tracker.xlsx")
    return s


def call_list(root: Path, reviews: Path, calls: int, country: str | None, out: Path, caller: str) -> int:
    """A call list from your own review file, using every month in it. The property ids are kept."""
    cfg = load(root)
    rows = [r for r in store.properties(store.read_reviews(reviews, 12), cfg["seed"], keep_ids=True) if r["learn"] >= cfg["min_learn"]]
    if not rows:
        raise ValueError(f"no property has {cfg['min_learn']} reviews yet")
    base = rank.base_rates(rows)
    planned = [x for x in rank.plan(rows, base, rank.strengths(rows, base, cfg["strengths"])) if country is None or x["row"]["country"].lower() == country.lower()]
    if not planned:
        raise ValueError(f"no property in {country} has enough reviews")
    from . import tracker
    tracker.write(planned[:calls], out, caller)
    return len(planned[:calls])
