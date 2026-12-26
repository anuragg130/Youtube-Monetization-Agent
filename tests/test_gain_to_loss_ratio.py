import pytest

from ytagent.growth import gain_to_loss_ratio


def test_ratio_of_gains_to_losses():
    assert gain_to_loss_ratio([100, 130, 120, 150]) == 6.0


def test_mostly_losing_series():
    assert gain_to_loss_ratio([100, 80, 90, 60]) == 0.2


def test_no_losses_returns_none():
    assert gain_to_loss_ratio([10, 10, 20]) is None


def test_needs_two_values():
    with pytest.raises(ValueError):
        gain_to_loss_ratio([10])
