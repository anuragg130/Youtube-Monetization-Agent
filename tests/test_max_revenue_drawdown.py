import pytest

from ytagent.revenue import max_revenue_drawdown


def test_peak_to_trough_of_rolling_totals():
    assert max_revenue_drawdown([5, 5, 1, 1, 4, 4], window=2) == 80.0


def test_rising_revenue_has_no_drawdown():
    assert max_revenue_drawdown([1, 2, 3, 4, 5], window=1) == 0.0


def test_short_series_gives_zero():
    assert max_revenue_drawdown([3.0, 1.0], window=7) == 0.0


def test_keeps_deepest_drop_after_recovery():
    assert max_revenue_drawdown([10, 5, 10, 8], window=1) == 50.0


@pytest.mark.parametrize("revenues, window", [([1, 2], 0), ([1, -2, 3], 1)])
def test_rejects_invalid_input(revenues, window):
    with pytest.raises(ValueError):
        max_revenue_drawdown(revenues, window=window)
