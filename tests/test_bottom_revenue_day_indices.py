import pytest

from ytagent.revenue import bottom_revenue_day_indices


def test_weakest_days_first_with_ties_by_position():
    assert bottom_revenue_day_indices([5.0, 0.0, 9.0, 2.0], n=2) == [3, 0]
    assert bottom_revenue_day_indices([4.0, 1.0, 4.0, 1.0]) == [1, 3, 0]


def test_skips_zero_days_and_caps_at_available():
    assert bottom_revenue_day_indices([0.0, 2.0, 0.0], n=5) == [1]
    assert bottom_revenue_day_indices([0.0, 0.0]) == []
    assert bottom_revenue_day_indices([]) == []


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        bottom_revenue_day_indices([1.0], n=0)
    with pytest.raises(ValueError):
        bottom_revenue_day_indices([1.0, -2.0])
