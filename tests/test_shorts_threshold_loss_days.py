import pytest

from ytagent.shorts import shorts_threshold_loss_days


def test_spike_ageing_out_loses_the_route():
    views = [10_000_000] + [0] * 95
    assert shorts_threshold_loss_days(views) == [90]


def test_regaining_and_losing_again():
    views = [100] + [0] * 89 + [0, 100] + [0] * 89 + [0]
    assert shorts_threshold_loss_days(views, threshold=100) == [90, 181]


def test_never_lost_or_never_reached():
    assert shorts_threshold_loss_days([100, 0, 0], threshold=100) == []
    assert shorts_threshold_loss_days([1, 2, 3], threshold=100) == []
    assert shorts_threshold_loss_days([]) == []


def test_invalid_input():
    with pytest.raises(ValueError):
        shorts_threshold_loss_days([1], threshold=-5)
    with pytest.raises(ValueError):
        shorts_threshold_loss_days([-1])
