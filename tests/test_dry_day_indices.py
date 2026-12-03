import pytest

from ytagent.revenue import dry_day_indices


def test_returns_positions_of_zero_days():
    assert dry_day_indices([3.0, 0.0, 2.0, 0.0]) == [1, 3]


def test_no_dry_days_and_empty():
    assert dry_day_indices([1.0, 0.5]) == []
    assert dry_day_indices([]) == []


def test_negative_revenue_rejected():
    with pytest.raises(ValueError):
        dry_day_indices([1.0, -2.0])
