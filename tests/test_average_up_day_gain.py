import pytest

from ytagent.growth import average_up_day_gain


def test_ignores_flat_and_losing_days():
    assert average_up_day_gain([100, 130, 120, 150, 150]) == 30.0


def test_rounded_to_two_decimals():
    assert average_up_day_gain([0, 1, 3, 4]) == pytest.approx(1.33)


def test_no_growth_returns_none():
    assert average_up_day_gain([100, 90, 90, 80]) is None


def test_requires_two_values():
    with pytest.raises(ValueError):
        average_up_day_gain([100])
