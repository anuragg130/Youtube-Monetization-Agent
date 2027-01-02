import pytest

from ytagent.revenue import days_since_best_revenue_day


def test_counts_days_after_the_peak():
    assert days_since_best_revenue_day([2.0, 9.0, 3.0, 4.0]) == 2


def test_record_on_last_day_is_zero():
    assert days_since_best_revenue_day([1.0, 2.0, 5.0]) == 0
    assert days_since_best_revenue_day([7.5]) == 0


def test_ties_use_the_earliest_peak():
    assert days_since_best_revenue_day([12.0, 30.5, 30.5]) == 1


def test_invalid_input_raises():
    with pytest.raises(ValueError):
        days_since_best_revenue_day([])
    with pytest.raises(ValueError):
        days_since_best_revenue_day([1.0, -1.0])
