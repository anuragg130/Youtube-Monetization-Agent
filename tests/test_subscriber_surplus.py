import pytest

from ytagent.eligibility import subscriber_surplus


def test_surplus_above_threshold():
    assert subscriber_surplus(1_250) == 250
    assert subscriber_surplus(10_000) == 9_000


def test_zero_at_or_below_threshold():
    assert subscriber_surplus(1_000) == 0
    assert subscriber_surplus(0) == 0


def test_negative_subscribers_rejected():
    with pytest.raises(ValueError):
        subscriber_surplus(-1)
