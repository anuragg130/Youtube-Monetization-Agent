import pytest

from ytagent.growth import average_down_day_loss, average_up_day_gain


def test_reports_positive_mean_loss():
    assert average_down_day_loss([100, 130, 120, 150, 140, 140]) == 10.0


def test_mirrors_up_day_gain_on_reversed_series():
    series = [100, 130, 120, 160, 150]
    assert average_down_day_loss(series[::-1]) == average_up_day_gain(series)


def test_no_losses_returns_none():
    assert average_down_day_loss([100, 100, 110]) is None


def test_requires_two_values():
    with pytest.raises(ValueError):
        average_down_day_loss([])
