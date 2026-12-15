import pytest

from ytagent.revenue import revenue_percentile


def test_revenue_percentile_nearest_rank():
    assert revenue_percentile([4.0, 1.5, 9.0, 3.0], 75) == 4.0
    assert revenue_percentile([4.0, 1.5, 9.0, 3.0], 100) == 9.0


def test_revenue_percentile_low_end():
    assert revenue_percentile([4.0, 1.5, 9.0, 3.0], 0) == 1.5
    assert revenue_percentile([2.345], 50) == 2.35


def test_revenue_percentile_validation():
    with pytest.raises(ValueError):
        revenue_percentile([], 50)
    with pytest.raises(ValueError):
        revenue_percentile([1.0, -2.0], 50)
    with pytest.raises(ValueError):
        revenue_percentile([1.0], 101)
