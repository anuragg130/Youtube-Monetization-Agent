import pytest

from ytagent.revenue import largest_revenue_jump


def test_biggest_gain_is_found():
    assert largest_revenue_jump([2.0, 2.5, 9.0, 3.0]) == (2, 6.5)


def test_ties_go_to_the_earliest_day():
    assert largest_revenue_jump([1.0, 3.0, 1.0, 3.0]) == (1, 2.0)


def test_no_rise_returns_none():
    assert largest_revenue_jump([5.0, 4.0, 4.0]) is None
    assert largest_revenue_jump([3.0]) is None
    assert largest_revenue_jump([]) is None


def test_rounds_to_cents():
    assert largest_revenue_jump([0.1, 0.3333]) == (1, 0.23)


def test_negative_amount_raises():
    with pytest.raises(ValueError):
        largest_revenue_jump([1.0, -2.0])
