import pytest

from ytagent.milestones import days_between_milestones


def test_gaps_between_consecutive_milestones():
    assert days_between_milestones([90, 120, 480, 510, 1020]) == {500: 2, 1000: 1}


def test_milestones_on_same_day_have_zero_gap():
    assert days_between_milestones([50, 600, 700]) == {500: 0}


def test_fewer_than_two_milestones():
    assert days_between_milestones([90, 95, 120]) == {}
    assert days_between_milestones([10]) == {}


def test_invalid_series_rejected():
    with pytest.raises(ValueError):
        days_between_milestones([])
    with pytest.raises(ValueError):
        days_between_milestones([10, -1])
