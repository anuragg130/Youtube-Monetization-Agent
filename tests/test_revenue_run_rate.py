import pytest

from ytagent.revenue import revenue_run_rate


def test_uses_only_the_recent_window():
    assert revenue_run_rate([1, 1, 1, 4, 4], window=2) == 120.0


def test_custom_period_length():
    assert revenue_run_rate([2.5] * 7, days=365) == 912.5


def test_window_equal_to_series_length():
    assert revenue_run_rate([1.0, 3.0], window=2, days=10) == 20.0


@pytest.mark.parametrize(
    "revenues, window, days",
    [([1.0, 2.0], 0, 30), ([1.0, 2.0], 1, 0), ([1.0], 2, 30), ([1.0, -2.0], 2, 30)],
)
def test_rejects_invalid_input(revenues, window, days):
    with pytest.raises(ValueError):
        revenue_run_rate(revenues, window=window, days=days)
