import pytest

from ytagent.growth import growth_streaks, longest_growth_streak


def test_lists_every_positive_run_in_order():
    assert growth_streaks([10, 12, 15, 15, 18, 17, 19, 20, 21]) == [2, 1, 3]


def test_never_rising_series_has_no_streaks():
    assert growth_streaks([50, 50, 49, 40]) == []


def test_longest_streak_matches_max_run():
    counts = [1, 2, 3, 3, 4, 5, 6, 7, 6]
    assert max(growth_streaks(counts)) == longest_growth_streak(counts)


def test_requires_two_values():
    with pytest.raises(ValueError):
        growth_streaks([100])
