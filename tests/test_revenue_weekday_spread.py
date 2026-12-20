import pytest

from ytagent.revenue import best_revenue_weekday, revenue_weekday_spread, worst_revenue_weekday


def test_matches_best_minus_worst():
    revenues = [3.0, 1.0, 2.0, 2.5, 6.0, 4.0, 1.5, 5.0]
    expected = best_revenue_weekday(revenues)[1] - worst_revenue_weekday(revenues)[1]
    assert revenue_weekday_spread(revenues) == pytest.approx(expected)
    assert revenue_weekday_spread(revenues) == 5.0


def test_single_weekday_has_no_spread():
    assert revenue_weekday_spread([7.25], start_weekday=3) == 0.0


def test_flat_revenue_has_no_spread():
    assert revenue_weekday_spread([2.0] * 14) == 0.0


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        revenue_weekday_spread([])
    with pytest.raises(ValueError):
        revenue_weekday_spread([1.0], start_weekday=9)
    with pytest.raises(ValueError):
        revenue_weekday_spread([1.0, -1.0])
