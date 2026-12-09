import pytest

from ytagent.revenue import week_over_week_revenue_changes


def test_growth_between_two_weeks():
    assert week_over_week_revenue_changes([1.0] * 7 + [1.5] * 7) == [50.0]


def test_drop_and_partial_week_ignored():
    revenues = [2.0] * 7 + [1.0] * 7 + [9.0] * 3
    assert week_over_week_revenue_changes(revenues) == [-50.0]


def test_zero_week_gives_none():
    assert week_over_week_revenue_changes([0.0] * 7 + [1.0] * 7 + [2.0] * 7) == [None, 100.0]


def test_custom_week_length():
    assert week_over_week_revenue_changes([1, 1, 2, 2, 3, 3], week_length=2) == [100.0, 50.0]


def test_fewer_than_two_weeks_is_empty():
    assert week_over_week_revenue_changes([1.0] * 10) == []


@pytest.mark.parametrize("revenues, week_length", [([1.0], 0), ([-1.0] * 7, 7)])
def test_invalid_input_rejected(revenues, week_length):
    with pytest.raises(ValueError):
        week_over_week_revenue_changes(revenues, week_length=week_length)
