import pytest

from ytagent.revenue import dry_streaks, longest_dry_streak


def test_lists_each_dry_run_in_order():
    assert dry_streaks([3.0, 0.0, 0.0, 2.0, 0.0]) == [2, 1]


def test_leading_and_trailing_runs_are_counted():
    assert dry_streaks([0.0, 1.0, 0.0, 0.0, 0.0]) == [1, 3]


def test_no_dry_days_and_empty():
    assert dry_streaks([1.0, 2.0]) == []
    assert dry_streaks([]) == []


def test_max_matches_longest_dry_streak():
    series = [0.0, 0.0, 4.0, 0.0, 0.0, 0.0, 1.5, 0.0]
    assert max(dry_streaks(series)) == longest_dry_streak(series)


def test_negative_revenue_rejected():
    with pytest.raises(ValueError):
        dry_streaks([0.0, -1.0])
