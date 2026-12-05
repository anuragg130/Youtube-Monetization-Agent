import pytest

from ytagent.growth import top_days_gain_share


def test_single_spike_dominates():
    assert top_days_gain_share([100, 110, 200, 205, 215]) == 78.26


def test_top_two_days():
    assert top_days_gain_share([100, 110, 200, 205, 215], n=2) == 86.96


def test_losing_days_ignored():
    assert top_days_gain_share([100, 120, 90, 110], n=2) == 100.0


def test_no_gains_gives_zero():
    assert top_days_gain_share([50, 50, 40]) == 0.0


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        top_days_gain_share([1, 2], n=0)
    with pytest.raises(ValueError):
        top_days_gain_share([1])
