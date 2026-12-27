import pytest

from ytagent.milestones import average_milestone_gap


def test_mean_of_gaps():
    assert average_milestone_gap([90, 120, 200, 300, 480, 510, 1020]) == 2.5


def test_same_day_crossings_count_as_zero():
    assert average_milestone_gap([90, 120, 300, 1020]) == 1.0


def test_fewer_than_two_milestones():
    assert average_milestone_gap([90, 120, 130]) is None


def test_invalid_series_rejected():
    with pytest.raises(ValueError):
        average_milestone_gap([])
    with pytest.raises(ValueError):
        average_milestone_gap([10, -3])
