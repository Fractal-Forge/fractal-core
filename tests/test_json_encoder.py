import json
from dataclasses import dataclass
from datetime import date, datetime, time, timezone
from decimal import Decimal
from uuid import UUID

import pytest

from fractal_core import EnhancedEncoder


def dumps(obj):
    return json.loads(json.dumps(obj, cls=EnhancedEncoder))


def test_datetime_becomes_an_isoformat_string():
    moment = datetime(2026, 7, 30, 12, 30, tzinfo=timezone.utc)

    assert dumps({"at": moment}) == {"at": "2026-07-30T12:30:00+00:00"}


def test_date_and_time_become_isoformat_strings():
    assert dumps({"d": date(2026, 7, 30), "t": time(12, 30)}) == {
        "d": "2026-07-30",
        "t": "12:30:00",
    }


def test_set_becomes_a_list():
    assert sorted(dumps({"tags": {"b", "a"}})["tags"]) == ["a", "b"]


def test_uuid_becomes_a_string():
    uid = UUID("948da73a-fc78-46c1-a658-f52a21a204e1")

    assert dumps({"id": uid}) == {"id": "948da73a-fc78-46c1-a658-f52a21a204e1"}


def test_decimal_becomes_a_two_decimal_string():
    assert dumps({"amount": Decimal("3.5")}) == {"amount": "3.50"}


def test_decimal_rounds_to_two_decimals():
    assert dumps({"amount": Decimal("3.456")}) == {"amount": "3.46"}


def test_an_arbitrary_object_falls_back_to_its_dict():
    @dataclass
    class Road:
        maximum_speed: int

    assert dumps({"road": Road(25)}) == {"road": {"maximum_speed": 25}}


def test_something_with_no_dict_still_raises():
    """The encoder must not silently swallow what it cannot represent.

    The ``__dict__`` fallback is broad, so it is worth pinning down that it is
    not universal: an object without one still fails loudly rather than
    encoding as something meaningless.
    """
    with pytest.raises(TypeError):
        json.dumps({"o": object()}, cls=EnhancedEncoder)
