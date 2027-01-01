import pytest

from ytagent.revenue import longest_rising_revenue_streak


def test_counts_consecutive_increases():
    assert longest_rising_revenue_streak([1.0, 2.0, 3.0, 2.5, 4.0]) == 2
    assert longest_rising_revenue_streak([5.0, 1.0, 2.0, 3.0, 4.0, 4.5]) == 4


def test_flat_days_break_the_streak():
    assert longest_rising_revenue_streak([1.0, 2.0, 2.0, 3.0]) == 1
    assert longest_rising_revenue_streak([3.0, 3.0, 3.0]) == 0


def test_short_input_gives_zero():
    assert longest_rising_revenue_streak([]) == 0
    assert longest_rising_revenue_streak([7.5]) == 0


def test_negative_revenue_rejected():
    with pytest.raises(ValueError):
        longest_rising_revenue_streak([1.0, -2.0, 3.0])
