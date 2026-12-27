import pytest

from ytagent.milestones import slowest_milestone_gap


def test_longest_gap_is_reported():
    assert slowest_milestone_gap([90, 120, 200, 300, 480, 510, 1020]) == (500, 4)


def test_ties_prefer_smaller_milestone():
    assert slowest_milestone_gap([90, 120, 300, 510, 700, 1020]) == (500, 2)


def test_fewer_than_two_milestones():
    assert slowest_milestone_gap([90, 120, 130]) is None
    assert slowest_milestone_gap([5]) is None


def test_invalid_series_rejected():
    with pytest.raises(ValueError):
        slowest_milestone_gap([])
    with pytest.raises(ValueError):
        slowest_milestone_gap([10, -3])
