import pytest

from ytagent.revenue import best_revenue_window


def test_finds_strongest_sliding_window():
    revenues = [1.0, 1.0, 5.0, 6.0, 1.0, 1.0]
    assert best_revenue_window(revenues, window=2) == (2, 11.0)


def test_window_spanning_whole_series():
    assert best_revenue_window([1.25, 2.5, 3.75], window=3) == (0, 7.5)


def test_ties_keep_earliest_window():
    assert best_revenue_window([2.0, 1.0, 2.0, 1.0], window=2) == (0, 3.0)


def test_invalid_input_raises():
    with pytest.raises(ValueError):
        best_revenue_window([1.0, 2.0], window=0)
    with pytest.raises(ValueError):
        best_revenue_window([1.0], window=2)
    with pytest.raises(ValueError):
        best_revenue_window([1.0, -2.0], window=1)
