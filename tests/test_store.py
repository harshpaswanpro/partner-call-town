import pytest

from calldesk import store


def test_counts_split_by_month_and_text_is_dropped(review_file):
    db = store.read_reviews(review_file(), 8)
    hotel, villa = store.properties(db, 1, keep_ids=True)
    assert (hotel["property"], hotel["learn"], hotel["later"]) == ("7", 8, 4)
    assert (hotel["parking_learn"], hotel["parking_later"]) == (4, 2)
    assert (villa["wifi_learn"], villa["wifi_later"]) == (3, 1)
    assert not {"words", "review_negative"} & {c[0] for c in db.execute("DESCRIBE reviews").fetchall()}


def test_published_rows_do_not_carry_the_source_id(review_file):
    rows = store.properties(store.read_reviews(review_file(), 8), 1)
    assert [r["property"] for r in rows] == ["P0001", "P0002"]
    assert "source_id" not in rows[0]


@pytest.mark.parametrize("bad,message", [([9, "India", "Hotel", 13, 8, ""], "month"), ([9, "India", "Hotel", 1, 11, ""], "score"), ([None, "India", "Hotel", 1, 8, ""], "property id")])
def test_bad_rows_stop_the_run(review_file, bad, message):
    with pytest.raises(ValueError, match=message):
        store.read_reviews(review_file([bad]), 8)


def test_a_missing_column_is_named(review_file):
    with pytest.raises(ValueError, match="review_negative"):
        store.read_reviews(review_file(head=["accommodation_id", "accommodation_country", "accommodation_type", "month", "review_score", "comment"]), 8)


def test_published_counts_add_up(root):
    rows = store.load_properties(root / "data/properties.csv")
    assert len(rows) == 5000
    assert sum(r["learn"] + r["later"] for r in rows) == 203787


def test_a_property_cannot_have_more_complaints_than_reviews(root, tmp_path):
    lines = (root / "data/properties.csv").read_text(encoding="utf8").splitlines()[:2]
    cells = lines[1].split(",")
    cells[6] = "99999"
    (tmp_path / "p.csv").write_text(lines[0] + "\n" + ",".join(cells) + "\n", encoding="utf8")
    with pytest.raises(ValueError, match="more complaints"):
        store.load_properties(tmp_path / "p.csv")
