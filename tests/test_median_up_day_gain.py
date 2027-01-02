import pytest

from ytagent.growth import average_up_day_gain, median_up_day_gain


def test_resists_a_single_spike():
    counts = [100, 105, 111, 211, 216]
    assert average_up_day_gain(counts) == 29.0
    assert median_up_day_gain(counts) == 5.5


def test_ignores_flat_and_losing_days():
    assert median_up_day_gain([100, 130, 120, 150, 150]) == 30.0


def test_no_growth_returns_none():
    assert median_up_day_gain([100, 90, 90, 80]) is None


def test_requires_two_values():
    with pytest.raises(ValueError):
        median_up_day_gain([100])
