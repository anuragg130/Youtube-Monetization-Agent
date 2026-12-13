import pytest

from ytagent.revenue import best_revenue_weekday


def test_uses_averages_not_totals():
    # Monday appears twice (2.0 + 2.0), Saturday once with 3.0.
    revenues = [2.0, 1.0, 1.0, 1.0, 1.0, 3.0, 1.0, 2.0]
    assert best_revenue_weekday(revenues) == ("Saturday", 3.0)


def test_start_weekday_and_ties():
    assert best_revenue_weekday([4.0, 4.0], start_weekday=4) == ("Friday", 4.0)


def test_averages_repeated_weekday():
    assert best_revenue_weekday([1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 2.0]) == ("Monday", 1.5)


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        best_revenue_weekday([])
    with pytest.raises(ValueError):
        best_revenue_weekday([1.0], start_weekday=-1)
    with pytest.raises(ValueError):
        best_revenue_weekday([-1.0])
