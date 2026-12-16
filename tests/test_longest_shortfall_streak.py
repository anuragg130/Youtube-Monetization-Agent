import pytest

from ytagent.growth import longest_gain_streak, longest_shortfall_streak


def test_counts_longest_run_below_threshold():
    assert longest_shortfall_streak([100, 112, 115, 119, 140, 143], 10) == 2


def test_zero_when_every_day_meets_target():
    assert longest_shortfall_streak([0, 10, 25, 40], 10) == 0


def test_gain_equal_to_threshold_is_not_a_shortfall():
    assert longest_shortfall_streak([0, 5, 10, 12], 5) == 1


def test_steady_low_growth_is_one_long_shortfall():
    counts = [0, 1, 2, 3, 4]
    assert longest_shortfall_streak(counts, 2) == 4
    assert longest_gain_streak(counts, 2) == 0


def test_requires_two_values():
    with pytest.raises(ValueError):
        longest_shortfall_streak([100], 10)
