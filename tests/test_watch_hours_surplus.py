import pytest

from ytagent.eligibility import watch_hours_surplus


def test_surplus_above_threshold():
    assert watch_hours_surplus(4_750.4) == 750.4
    assert watch_hours_surplus(5_000) == 1_000.0


def test_zero_at_or_below_threshold():
    assert watch_hours_surplus(4_000) == 0.0
    assert watch_hours_surplus(1_200.5) == 0.0


def test_negative_hours_rejected():
    with pytest.raises(ValueError):
        watch_hours_surplus(-0.1)
