import csv
from pathlib import Path

import pytest

from calldesk import report, store

ROOT = Path(__file__).resolve().parents[1]
HEAD = ["accommodation_id", "accommodation_country", "accommodation_type", "month", "review_score", "review_negative"]


@pytest.fixture(scope="session")
def root():
    return ROOT


@pytest.fixture(scope="session")
def rows():
    return report.eligible(store.load_properties(ROOT / "data/properties.csv"), report.load(ROOT))


@pytest.fixture(scope="session")
def out():
    return report.summary(ROOT)[0]


@pytest.fixture
def review_file(tmp_path):
    """Made-up reviews: hotel 7 has a parking problem, hotel 8 has weak Wi-Fi."""
    def make(extra=(), head=HEAD):
        path = tmp_path / "reviews.csv"
        with open(path, "w", encoding="utf8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(head)
            for i in range(12):
                w.writerow([7, "India", "Hotel", i + 1, 8.0, "There was no parking near the hotel." if i % 2 else "Nothing at all"])
                w.writerow([8, "Italy", "Villa", i + 1, 9.0, "The wifi didn&#39;t reach our room" if i % 3 == 0 else ""])
            w.writerows(extra)
        return path
    return make
