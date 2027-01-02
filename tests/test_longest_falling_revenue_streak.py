import pytest

from ytagent.revenue import longest_falling_revenue_streak


def test_counts_consecutive_drops():
    assert longest_falling_revenue_streak([5.0, 4.0, 3.0, 3.5, 2.0]) == 2
    assert longest_falling_revenue_streak([1.0, 9.0, 8.0, 7.0, 6.0, 6.5]) == 3


def test_flat_days_break_the_streak():
    assert longest_falling_revenue_streak([4.0, 3.0, 3.0, 2.0]) == 1
    assert longest_falling_revenue_streak([2.0, 2.0, 2.0]) == 0


def test_short_input_gives_zero():
    assert longest_falling_revenue_streak([]) == 0
    assert longest_falling_revenue_streak([3.0]) == 0


def test_negative_revenue_rejected():
    with pytest.raises(ValueError):
        longest_falling_revenue_streak([3.0, -1.0])
