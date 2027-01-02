import pytest

from ytagent.shorts import days_above_shorts_threshold, longest_shorts_threshold_streak


def test_single_run():
    assert longest_shorts_threshold_streak([60, 50, 0, 0], threshold=100) == 3


def test_broken_runs_pick_the_longest():
    views = [100] + [0] * 89 + [0, 100] + [0] * 3
    # held for days 0-89 (90 days), lost on day 90, then held again for 4 days
    assert longest_shorts_threshold_streak(views, threshold=100) == 90
    assert days_above_shorts_threshold(views, threshold=100) == 94


def test_never_reached_or_empty():
    assert longest_shorts_threshold_streak([1, 2, 3], threshold=100) == 0
    assert longest_shorts_threshold_streak([]) == 0


def test_invalid_input():
    with pytest.raises(ValueError):
        longest_shorts_threshold_streak([1], threshold=0)
    with pytest.raises(ValueError):
        longest_shorts_threshold_streak([5, -1])
