import pytest

from ytagent.shorts import days_above_shorts_threshold


def test_counts_days_at_or_above_threshold():
    assert days_above_shorts_threshold([60, 50, 0, 0], threshold=100) == 3
    assert days_above_shorts_threshold([100, 0], threshold=100) == 2


def test_spike_ages_out_of_the_window():
    views = [10_000_000] + [0] * 95
    assert days_above_shorts_threshold(views) == 90


def test_never_reached_and_empty():
    assert days_above_shorts_threshold([1, 2, 3], threshold=100) == 0
    assert days_above_shorts_threshold([]) == 0


def test_invalid_input():
    with pytest.raises(ValueError):
        days_above_shorts_threshold([1, 2], threshold=0)
    with pytest.raises(ValueError):
        days_above_shorts_threshold([1, -2])
