import pytest

from ytagent.revenue import weekend_revenue_share


def test_share_of_weekend_revenue():
    # Monday..Sunday: weekend earns 3.0 + 5.0 out of 16.0.
    assert weekend_revenue_share([1.0, 1.0, 2.0, 2.0, 2.0, 3.0, 5.0]) == 50.0


def test_respects_start_weekday():
    # Series starts on Saturday, so the first two days are the weekend.
    assert weekend_revenue_share([4.0, 4.0, 2.0], start_weekday=5) == 80.0


def test_no_revenue_returns_zero():
    assert weekend_revenue_share([0.0, 0.0]) == 0.0
    assert weekend_revenue_share([]) == 0.0


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        weekend_revenue_share([1.0], start_weekday=7)
    with pytest.raises(ValueError):
        weekend_revenue_share([-1.0])
