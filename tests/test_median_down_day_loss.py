import pytest

from ytagent.growth import average_down_day_loss, median_down_day_loss


def test_resists_a_single_crash():
    counts = [100, 98, 96, 46, 44]
    assert average_down_day_loss(counts) == 14.0
    assert median_down_day_loss(counts) == 2.0


def test_ignores_flat_and_growing_days():
    assert median_down_day_loss([100, 130, 120, 150, 140, 140, 125]) == 10.0


def test_no_loss_returns_none():
    assert median_down_day_loss([100, 110, 110, 120]) is None


def test_requires_two_values():
    with pytest.raises(ValueError):
        median_down_day_loss([100])
