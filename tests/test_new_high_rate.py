import pytest

from ytagent.growth import new_high_rate


def test_counts_record_days():
    assert new_high_rate([100, 120, 115, 130, 130, 150]) == 0.6


def test_every_day_a_record():
    assert new_high_rate([1, 2, 3, 4]) == 1.0


def test_never_beats_first_value():
    assert new_high_rate([100, 90, 100, 80]) == 0.0


def test_rounds_to_four_decimals():
    assert new_high_rate([1, 2, 1, 1]) == 0.3333


def test_rejects_short_series():
    with pytest.raises(ValueError):
        new_high_rate([100])
    with pytest.raises(ValueError):
        new_high_rate([])
