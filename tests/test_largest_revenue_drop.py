import pytest

from ytagent.revenue import largest_revenue_drop, largest_revenue_jump


def test_biggest_fall_is_found():
    assert largest_revenue_drop([2.0, 9.0, 3.0, 2.5]) == (2, 6.0)


def test_ties_go_to_the_earliest_day():
    assert largest_revenue_drop([3.0, 1.0, 3.0, 1.0]) == (1, 2.0)


def test_mirrors_largest_jump_on_reversed_series():
    series = [1.0, 4.0, 2.0, 8.0]
    assert largest_revenue_jump(series) == (3, 6.0)
    assert largest_revenue_drop(series[::-1]) == (1, 6.0)


def test_no_fall_returns_none():
    assert largest_revenue_drop([1.0, 2.0, 2.0]) is None
    assert largest_revenue_drop([4.0]) is None
    assert largest_revenue_drop([]) is None


def test_rounds_and_validates():
    assert largest_revenue_drop([0.3333, 0.1]) == (1, 0.23)
    with pytest.raises(ValueError):
        largest_revenue_drop([1.0, -2.0])
