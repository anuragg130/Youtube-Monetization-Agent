import pytest

from ytagent.growth import longest_record_drought


def test_gap_between_records():
    assert longest_record_drought([100, 120, 115, 110, 130, 125]) == 2


def test_trailing_drought_counts():
    assert longest_record_drought([100, 150, 140, 140, 130, 120]) == 4


def test_record_every_day_and_single_value():
    assert longest_record_drought([1, 2, 3, 4]) == 0
    assert longest_record_drought([42]) == 0


def test_plateau_is_not_a_record():
    assert longest_record_drought([10, 10, 10]) == 2


def test_empty_raises():
    with pytest.raises(ValueError):
        longest_record_drought([])
