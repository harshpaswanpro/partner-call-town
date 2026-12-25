import json
import re

import pytest

from calldesk import __main__, rank, report, store


def rounded(x):
    if isinstance(x, float):
        return round(x, 9)
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    return [rounded(v) for v in x] if isinstance(x, list) else x


def test_saved_report_matches_the_data(root, out):
    assert rounded(json.loads((root / "reports/summary.json").read_text(encoding="utf8"))) == rounded(out)


def test_more_calls_never_cover_less(out):
    for k in ("planned", "busy_own", "busy_script", "worst_script"):
        v = [out["covered"][c][k] for c in ("50", "100", "250", "500")]
        assert v == sorted(v)


def test_readme_numbers_come_from_the_report(root, out):
    text = (root / "README.md").read_text(encoding="utf8")
    for v in out["covered"]["100"].values():
        assert f"{v:,}" in text
    for v in (out["totals"]["reviews"], out["checked_properties"], out["later_complaints"], out["one_topic_each"]["planned"]):
        assert f"{v:,}" in text


def test_page_holds_the_same_data_and_loads_nothing(root, rows, out):
    page = (root / "docs/index.html").read_text(encoding="utf8")
    d = json.loads(re.search(r"const D=(.*);\n", page).group(1))
    assert rounded(d["s"]) == rounded(out) and len(d["rows"]) == len(rows)
    assert not re.search(r'(src|href)="https?://(?!github\.com/harshpaswanpro)', page)
    assert all(len(v) <= 40 and max(v) < len(rows) for v in d["towns"].values())


def test_no_review_text_is_published(root):
    for f in (root / "data").glob("*.csv"):
        with open(f, encoding="utf8") as fh:
            assert not any(len(cell) > 40 for line in fh for cell in line.rstrip("\n").split(","))
    assert store.load_properties(root / "data/properties.csv")


def test_call_list_from_your_own_file(review_file, root, tmp_path):
    from openpyxl import load_workbook
    out = tmp_path / "calls.xlsx"
    assert __main__.main(["--root", str(root), "calls", str(review_file()), "--calls", "5", "--country", "india", "--caller", "Asha", "--out", str(out)]) == 0
    wb = load_workbook(out)
    ws = wb["Calls"]
    assert ws.max_row == 2
    assert (ws["B2"].value, ws["F2"].value, ws["G2"].value) == ("7", "Parking", 6)
    assert "Asha" in ws["H2"].value and "6 of 12" in ws["H2"].value
    assert wb["Summary"]["B1"].value.startswith("=COUNTA")


@pytest.mark.parametrize("args", [["calls", "missing.csv"], ["prepare", "missing.csv"]])
def test_a_missing_file_gives_a_clear_error(root, args, caplog):
    assert __main__.main(["--root", str(root), *args]) == 1
    assert "no review file" in caplog.text


def test_towns_are_the_same_every_time(rows, root):
    cfg = report.load(root)
    assert report.towns(rows, cfg) == report.towns(rows, cfg)
    assert "India" in report.towns(rows, cfg)
    assert rank.base_rates(rows)["noise"] > 0
