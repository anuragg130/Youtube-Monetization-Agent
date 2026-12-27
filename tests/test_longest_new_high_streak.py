import pytest

from ytagent.growth import longest_new_high_streak


def test_longest_run_of_records():
    assert longest_new_high_streak([100, 120, 130, 125, 140, 150, 160]) == 3


def test_plateau_breaks_streak():
    assert longest_new_high_streak([100, 120, 120, 130]) == 1


def test_no_new_highs():
    assert longest_new_high_streak([100, 90, 80]) == 0
    assert longest_new_high_streak([100]) == 0


def test_empty_rejected():
    with pytest.raises(ValueError):
        longest_new_high_streak([])
