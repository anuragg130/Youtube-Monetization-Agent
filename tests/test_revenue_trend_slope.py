import pytest

from ytagent.revenue import revenue_trend_slope


def test_upward_trend():
    assert revenue_trend_slope([1.0, 2.0, 2.0, 4.0]) == pytest.approx(0.9)


def test_downward_and_flat_trends():
    assert revenue_trend_slope([5.0, 4.0, 3.0]) == pytest.approx(-1.0)
    assert revenue_trend_slope([2.5, 2.5, 2.5]) == 0.0


def test_short_series():
    assert revenue_trend_slope([]) == 0.0
    assert revenue_trend_slope([3.0]) == 0.0


def test_rejects_negative_amounts():
    with pytest.raises(ValueError):
        revenue_trend_slope([1.0, -1.0])
