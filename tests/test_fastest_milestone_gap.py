import pytest

from ytagent.milestones import fastest_milestone_gap


def test_shortest_gap_is_reported():
    assert fastest_milestone_gap([90, 120, 200, 300, 480, 510, 1020]) == (1000, 1)


def test_ties_prefer_smaller_milestone():
    assert fastest_milestone_gap([90, 120, 300, 510, 700, 1020]) == (500, 2)


def test_same_day_crossing_gives_zero_gap():
    assert fastest_milestone_gap([90, 120, 300, 1020]) == (1000, 0)


def test_fewer_than_two_milestones():
    assert fastest_milestone_gap([90, 120, 130]) is None


def test_invalid_series_rejected():
    with pytest.raises(ValueError):
        fastest_milestone_gap([])
    with pytest.raises(ValueError):
        fastest_milestone_gap([10, -3])
