import pytest

from ytagent.revenue import days_since_last_earning


def test_counts_days_after_last_earning_day():
    assert days_since_last_earning([3.0, 0.0, 0.0]) == 2


def test_latest_day_earning_gives_zero():
    assert days_since_last_earning([0.0, 4.0]) == 0


def test_never_earned_returns_none():
    assert days_since_last_earning([0.0, 0.0]) is None
    assert days_since_last_earning([]) is None


def test_negative_revenue_rejected():
    with pytest.raises(ValueError):
        days_since_last_earning([1.0, -0.5])
