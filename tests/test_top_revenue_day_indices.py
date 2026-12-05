import pytest

from ytagent.revenue import top_revenue_day_indices


def test_best_days_first_with_ties_by_position():
    assert top_revenue_day_indices([5.0, 0.0, 9.0, 5.0], n=2) == [2, 0]
    assert top_revenue_day_indices([5.0, 0.0, 9.0, 5.0], n=3) == [2, 0, 3]


def test_skips_zero_days_and_caps_at_available():
    assert top_revenue_day_indices([0.0, 2.0, 0.0], n=5) == [1]
    assert top_revenue_day_indices([0.0, 0.0]) == []
    assert top_revenue_day_indices([]) == []


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        top_revenue_day_indices([1.0], n=0)
    with pytest.raises(ValueError):
        top_revenue_day_indices([1.0, -2.0])
