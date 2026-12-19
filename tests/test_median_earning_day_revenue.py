import pytest

from ytagent.revenue import average_earning_day_revenue, median_earning_day_revenue


def test_ignores_dry_days():
    assert median_earning_day_revenue([0.0, 2.0, 3.0, 40.0]) == 3.0


def test_resists_a_viral_day_unlike_the_mean():
    revenues = [1.0, 1.5, 2.0, 100.0]
    assert median_earning_day_revenue(revenues) == 1.75
    assert average_earning_day_revenue(revenues) > 25


def test_no_earning_days_returns_zero():
    assert median_earning_day_revenue([0.0, 0.0]) == 0.0
    assert median_earning_day_revenue([]) == 0.0


def test_negative_amount_raises():
    with pytest.raises(ValueError):
        median_earning_day_revenue([1.0, -0.5])
