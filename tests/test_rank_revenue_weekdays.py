import pytest

from ytagent.revenue import best_revenue_weekday, rank_revenue_weekdays, worst_revenue_weekday


def test_ranks_by_average_best_first():
    revenues = [2.0, 1.0, 5.0]
    assert rank_revenue_weekdays(revenues) == [("Wednesday", 5.0), ("Monday", 2.0), ("Tuesday", 1.0)]


def test_ends_match_best_and_worst():
    revenues = [2.0, 1.0, 1.0, 4.0, 1.0, 3.0, 0.5, 2.0, 6.0]
    ranked = rank_revenue_weekdays(revenues, start_weekday=2)
    assert ranked[0] == best_revenue_weekday(revenues, start_weekday=2)
    assert ranked[-1] == worst_revenue_weekday(revenues, start_weekday=2)
    assert len(ranked) == 7


def test_ties_keep_monday_first_order():
    assert rank_revenue_weekdays([1.0, 1.0]) == [("Monday", 1.0), ("Tuesday", 1.0)]


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        rank_revenue_weekdays([])
    with pytest.raises(ValueError):
        rank_revenue_weekdays([1.0], start_weekday=7)
