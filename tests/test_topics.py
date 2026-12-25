import re

import pytest

from calldesk.scripts import SCRIPTS
from calldesk.topics import CALL, FIXES, TOPICS

YES = {
    "checkin": "we had to wait an hour for check-in", "find": "it was hard to find the entrance", "listing": "the room was not as advertised",
    "charges": "there was an extra charge for towels", "parking": "parking was expensive", "reply": "no reply to my message",
    "clean": "the bathroom was dirty", "noise": "very noisy at night", "breakfast": "breakfast was very basic", "staff": "the staff were rude", "wifi": "the wi-fi was weak",
}
NO = {
    "find": "very hard to find something not to like", "charges": "would have liked extra coffee", "staff": "we didn't complain to staff",
    "parking": "easy walk from the car park", "breakfast": "nothing, we loved the breakfast", "clean": "everything was clean", "checkin": "leave your key with the driver",
}


@pytest.mark.parametrize("topic,text", YES.items())
def test_a_plain_complaint_is_tagged(topic, text):
    assert re.search(TOPICS[topic][2], text)


@pytest.mark.parametrize("topic,text", NO.items())
def test_words_that_look_alike_are_not_tagged(topic, text):
    assert not re.search(TOPICS[topic][2], text)


def test_every_call_topic_has_a_script_and_nothing_else_does():
    assert set(SCRIPTS) == set(CALL)
    assert {v[1] for v in TOPICS.values()} == set(FIXES)
    assert all(len(v) == 3 and v[0].endswith("?") for v in SCRIPTS.values())
