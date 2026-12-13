import pytest

from ytagent.revenue import worst_revenue_weekday


def test_picks_lowest_weekday_average():
    # Monday-start week plus an extra Monday: Monday averages (2 + 2) / 2.
    revenues = [2.0, 1.5, 3.0, 0.5, 2.5, 4.0, 3.5, 2.0]
    assert worst_revenue_weekday(revenues) == ("Thursday", 0.5)


def test_respects_start_weekday():
    assert worst_revenue_weekday([5.0, 1.0], start_weekday=5) == ("Sunday", 1.0)


def test_ties_keep_earlier_weekday():
    assert worst_revenue_weekday([1.0, 1.0, 1.0]) == ("Monday", 1.0)


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        worst_revenue_weekday([])
    with pytest.raises(ValueError):
        worst_revenue_weekday([1.0], start_weekday=7)
    with pytest.raises(ValueError):
        worst_revenue_weekday([-1.0])
