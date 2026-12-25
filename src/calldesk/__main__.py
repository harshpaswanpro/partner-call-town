"""calldesk prepare | report | order | calls | sample"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from . import report, store
from .chart import NAMES
from .topics import CALL, TOPICS


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="calldesk", description="Decide which partners to call, and what to talk about.")
    p.add_argument("--root", type=Path, default=Path.cwd())
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("prepare", help="turn the official review file into counts")
    a.add_argument("reviews", type=Path)
    sub.add_parser("report", help="work everything out from the counts and write the page")
    sub.add_parser("order", help="compare the planned order with simple habits")
    c = sub.add_parser("calls", help="write an Excel call list from your own review file")
    c.add_argument("reviews", type=Path)
    c.add_argument("--calls", type=int, default=100)
    c.add_argument("--country")
    c.add_argument("--caller", default="[your name]")
    c.add_argument("--out", type=Path, default=Path("calls.xlsx"))
    s = sub.add_parser("sample", help="print tagged comments so a person can check them")
    s.add_argument("reviews", type=Path)
    s.add_argument("--each", type=int, default=10)
    x = p.parse_args(argv)
    try:
        if x.cmd == "prepare":
            t = report.prepare(x.root, x.reviews)
            logging.info("kept counts for %s properties; no review text was saved", f"{t['properties']:,}")
        elif x.cmd == "report":
            r = report.write(x.root)
            logging.info("checked %s properties and wrote the report, page, chart and tracker", f"{r['checked_properties']:,}")
        elif x.cmd == "order":
            r, _ = report.summary(x.root)
            print(f"{'calls':<34}" + "".join(f"{c:>8}" for c in r["covered"]))
            for k, name in NAMES.items():
                print(f"{name:<34}" + "".join(f"{v[k]:>8,}" for v in r["covered"].values()))
        elif x.cmd == "calls":
            if x.calls < 1:
                raise ValueError("ask for at least one call")
            n = report.call_list(x.root, x.reviews, x.calls, x.country, x.out, x.caller)
            logging.info("wrote %s calls to %s", n, x.out)
        elif x.cmd == "sample":
            db = store.read_reviews(x.reviews, 12)
            for t in CALL:
                rows = db.execute("SELECT review_negative FROM read_csv_auto($f, sample_size = -1) WHERE regexp_matches(lower(review_negative), $r) "
                                  "ORDER BY hash(review_negative) LIMIT $n", {"f": str(x.reviews), "r": TOPICS[t][2], "n": x.each}).fetchall()
                print(f"\n{TOPICS[t][0]}")
                for (text,) in rows:
                    print("  -", " ".join(text.split())[:240])
    except (ValueError, FileNotFoundError) as err:
        logging.error("%s", err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
