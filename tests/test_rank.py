import random

from calldesk import rank
from calldesk.topics import CALL


def place(name, learn, later=10, **hits):
    r = {"property": name, "country": "X", "kind": "Hotel", "learn": learn, "later": later, "score": 8.0}
    for t in CALL:
        r[f"{t}_learn"], r[f"{t}_later"] = hits.get(t, (0, 0))
    return r


def test_two_complaints_in_ten_rank_below_many_in_a_hundred():
    rows = [place("small", 10, parking=(2, 0)), place("big", 100, parking=(18, 3))]
    got = rank.plan(rows, dict.fromkeys(CALL, 0.02), dict.fromkeys(CALL, 40))
    assert [x["property"] for x in got] == ["big", "small"]
    assert got[1]["rate"] < 2 / 10


def test_shrinkage_can_change_the_topic():
    # one rare complaint in ten reviews is weaker evidence than one common complaint
    row = place("a", 10, reply=(1, 0), noise=(1, 0))
    base = {**dict.fromkeys(CALL, 0.001), "noise": 0.06}
    assert rank.plan([row], base, dict.fromkeys(CALL, 40))[0]["topic"] == "noise"


def test_strength_is_high_when_properties_do_not_differ():
    rng = random.Random(3)
    same = [place(str(i), 60, noise=(sum(rng.random() < 0.1 for _ in range(60)), 0)) for i in range(150)]
    mixed = [place(str(i), 60, noise=(30 if i % 5 == 0 else 1, 0)) for i in range(150)]
    grid = [5, 20, 140]
    assert rank.strengths(same, rank.base_rates(same), grid)["noise"] == 140
    assert rank.strengths(mixed, rank.base_rates(mixed), grid)["noise"] == 5


def test_only_the_topic_discussed_counts():
    r = place("a", 20, noise=(5, 4), wifi=(1, 7))
    assert rank.covered([(r, "noise")], 1) == 4
    assert rank.covered([(r, "noise")], 0) == 0


def test_the_later_months_never_change_the_plan(rows):
    some = rows[:300]
    base = rank.base_rates(some)
    w = dict.fromkeys(CALL, 40)
    before = [(x["property"], x["topic"]) for x in rank.plan(some, base, w)]
    wiped = [{**r, **{f"{t}_later": 0 for t in CALL}} for r in some]
    assert before == [(x["property"], x["topic"]) for x in rank.plan(wiped, rank.base_rates(wiped), w)]
