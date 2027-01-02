import pytest

from ytagent.milestones import days_since_last_milestone


def test_milestone_on_final_day():
    assert days_since_last_milestone([90, 120, 200, 480, 510]) == 0


def test_counts_days_after_latest_crossing():
    assert days_since_last_milestone([90, 120, 200, 480, 510, 530, 560]) == 2


def test_dips_do_not_reset_the_clock():
    assert days_since_last_milestone([90, 120, 95, 110, 105]) == 3


def test_no_milestone_returns_none():
    assert days_since_last_milestone([120, 130, 140]) is None


def test_invalid_series_rejected():
    with pytest.raises(ValueError):
        days_since_last_milestone([])
    with pytest.raises(ValueError):
        days_since_last_milestone([10, -1])
