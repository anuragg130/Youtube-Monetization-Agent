import pytest

from ytagent.growth import new_high_days


def test_marks_record_breaking_days():
    assert new_high_days([100, 120, 115, 130, 130, 150]) == [1, 3, 5]


def test_flat_or_falling_series_has_no_new_highs():
    assert new_high_days([50, 50, 40, 30]) == []


def test_single_value():
    assert new_high_days([7]) == []


def test_empty_rejected():
    with pytest.raises(ValueError):
        new_high_days([])
