import pytest

from ytagent.growth import underwater_day_share


def test_counts_days_below_running_peak():
    assert underwater_day_share([100, 120, 110, 115, 130]) == 50.0


def test_steady_growth_is_never_underwater():
    assert underwater_day_share([1, 2, 3, 4]) == 0.0


def test_ties_with_peak_are_not_underwater():
    assert underwater_day_share([100, 100, 90, 100]) == 33.33


def test_never_recovers():
    assert underwater_day_share([200, 150, 180, 190]) == 100.0


def test_rejects_short_series():
    with pytest.raises(ValueError):
        underwater_day_share([5])
