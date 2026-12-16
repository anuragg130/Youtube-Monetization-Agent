import pytest

from ytagent.growth import longest_gain_streak


def test_longest_gain_streak_finds_longest_run():
    assert longest_gain_streak([100, 112, 125, 128, 140, 152], 10) == 2


def test_longest_gain_streak_threshold_is_inclusive():
    assert longest_gain_streak([0, 5, 10, 15], 5) == 3


def test_longest_gain_streak_zero_when_never_met():
    assert longest_gain_streak([10, 11, 12], 5) == 0


def test_longest_gain_streak_with_losses_and_negative_threshold():
    assert longest_gain_streak([50, 45, 40, 60, 30], -5) == 3


def test_longest_gain_streak_needs_two_values():
    with pytest.raises(ValueError):
        longest_gain_streak([10], 1)
