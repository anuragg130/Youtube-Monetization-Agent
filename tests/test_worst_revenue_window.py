import pytest

from ytagent.revenue import worst_revenue_window


def test_finds_weakest_sliding_window():
    revenues = [4.0, 5.0, 0.5, 0.25, 3.0, 6.0]
    assert worst_revenue_window(revenues, window=2) == (2, 0.75)


def test_window_spanning_whole_series():
    assert worst_revenue_window([1.25, 2.5, 3.75], window=3) == (0, 7.5)


def test_ties_keep_earliest_window():
    assert worst_revenue_window([1.0, 2.0, 1.0, 2.0], window=2) == (0, 3.0)


def test_invalid_input_raises():
    with pytest.raises(ValueError):
        worst_revenue_window([1.0, 2.0], window=0)
    with pytest.raises(ValueError):
        worst_revenue_window([1.0], window=2)
    with pytest.raises(ValueError):
        worst_revenue_window([1.0, -2.0], window=1)
