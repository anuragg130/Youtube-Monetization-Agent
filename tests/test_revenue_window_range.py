import pytest

from ytagent.revenue import revenue_window_range


def test_gap_between_best_and_worst_windows():
    revenues = [1.0, 2.0, 3.0, 10.0, 0.5, 0.5]
    # best 2-day window: 3 + 10 = 13; worst: 0.5 + 0.5 = 1
    assert revenue_window_range(revenues, window=2) == 12.0


def test_single_window_and_flat_income_give_zero():
    assert revenue_window_range([4.0, 4.0, 4.0], window=3) == 0.0
    assert revenue_window_range([2.5] * 14) == 0.0


def test_invalid_input():
    with pytest.raises(ValueError):
        revenue_window_range([1.0, 2.0], window=0)
    with pytest.raises(ValueError):
        revenue_window_range([1.0, 2.0], window=3)
    with pytest.raises(ValueError):
        revenue_window_range([1.0, -2.0], window=1)
