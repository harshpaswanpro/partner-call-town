"""Turn a review file into counts. No review text goes any further than this module."""
from __future__ import annotations

import csv
import logging
import random
from importlib import resources
from pathlib import Path

import duckdb

from .topics import CALL, TOPICS

NEEDS = {"accommodation_id", "accommodation_country", "accommodation_type", "month", "review_score", "review_negative"}
FIELDS = ["property", "country", "kind", "learn", "later", "score"] + [f"{t}_{w}" for w in ("learn", "later") for t in CALL]


def _sql(name: str) -> str:
    return resources.files("calldesk").joinpath("sql", name).read_text(encoding="utf8")


def read_reviews(path: Path, split: int) -> duckdb.DuckDBPyConnection:
    if not path.is_file():
        raise FileNotFoundError(f"no review file at {path}")
    db = duckdb.connect()
    have = {r[0] for r in db.execute("DESCRIBE SELECT * FROM read_csv_auto($f, sample_size = -1)", {"f": str(path)}).fetchall()}
    if NEEDS - have:
        raise ValueError(f"{path.name} is missing columns: {', '.join(sorted(NEEDS - have))}")
    flags = ", ".join(f"regexp_matches(words, $${rule}$$) AS {t}" for t, (_, _, rule) in TOPICS.items())
    db.execute(_sql("reviews.sql").replace("{flags}", flags), {"file": str(path)})
    check(db)
    counts = ", ".join(f"count(*) FILTER ({t} AND month <= $split) AS {t}_learn, count(*) FILTER ({t} AND month > $split) AS {t}_later" for t in CALL)
    db.execute(_sql("properties.sql").replace("{counts}", counts), {"split": split})
    return db


def check(db: duckdb.DuckDBPyConnection) -> None:
    n, no_id, bad_month, bad_score = db.execute(
        "SELECT count(*), count(*) FILTER (source_id IS NULL), count(*) FILTER (month IS NULL OR month NOT BETWEEN 1 AND 12), "
        "count(*) FILTER (score IS NULL OR score NOT BETWEEN 1 AND 10) FROM reviews").fetchone()
    if not n:
        raise ValueError("the review file is empty")
    for bad, what in ((no_id, "no property id"), (bad_month, "a month outside 1 to 12"), (bad_score, "a score outside 1 to 10")):
        if bad:
            raise ValueError(f"{bad} reviews have {what}")
    logging.info("read %s reviews", f"{n:,}")


def topic_table(db: duckdb.DuckDBPyConnection) -> list[dict]:
    rows = []
    for t in TOPICS:
        cur = db.execute(_sql("topics.sql").replace("{topic}", t))
        rows.append(dict(zip([d[0] for d in cur.description], cur.fetchone(), strict=True)))
    return rows


def totals(db: duckdb.DuckDBPyConnection) -> dict:
    any_call = " OR ".join(CALL)
    r = db.execute(f"SELECT count(*), count(DISTINCT source_id), count(DISTINCT country), round(avg(score), 2), "
                   f"count(*) FILTER (has_dislike), count(*) FILTER ({any_call}) FROM reviews").fetchone()
    return dict(zip(("reviews", "properties", "countries", "score", "with_dislike", "with_call_topic"), r, strict=True))


def properties(db: duckdb.DuckDBPyConnection, seed: int, keep_ids: bool = False) -> list[dict]:
    """Rows with fresh numbers in a shuffled order, so a published row does not carry the source id."""
    cur = db.execute("SELECT * FROM properties ORDER BY source_id")
    names = [d[0] for d in cur.description]
    rows = [dict(zip(names, r, strict=True)) for r in cur.fetchall()]
    if not keep_ids:
        random.Random(seed).shuffle(rows)
    for i, r in enumerate(rows, 1):
        r["property"] = str(r["source_id"]) if keep_ids else f"P{i:04d}"
    return [{k: r[k] for k in FIELDS} for r in rows]


def write_rows(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def load_properties(path: Path) -> list[dict]:
    with open(path, encoding="utf8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if not rows or set(FIELDS) - set(rows[0]):
        raise ValueError(f"{path.name} is empty or is missing columns")
    for r in rows:
        for k in FIELDS[3:]:
            r[k] = (float(r[k]) if r[k] else None) if k == "score" else int(r[k])
        for w in ("learn", "later"):
            if any(r[f"{t}_{w}"] > r[w] for t in CALL):
                raise ValueError(f"{r['property']} has more complaints than reviews")
    if len({r["property"] for r in rows}) != len(rows):
        raise ValueError(f"{path.name} lists a property twice")
    return rows
