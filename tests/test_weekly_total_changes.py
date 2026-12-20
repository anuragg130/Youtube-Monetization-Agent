import pytest

from ytagent.growth import weekly_total_changes


def test_week_over_week_percent_change():
    assert weekly_total_changes([10] * 7 + [15] * 7) == [50.0]


def test_partial_week_ignored():
    assert weekly_total_changes([10] * 7 + [5] * 7 + [100] * 3) == [-50.0]


def test_zero_week_gives_none():
    assert weekly_total_changes([0] * 2 + [3] * 2 + [6] * 2, week_length=2) == [None, 100.0]


def test_single_week_has_no_changes_and_bad_input_raises():
    assert weekly_total_changes([1] * 7) == []
    with pytest.raises(ValueError):
        weekly_total_changes([])
    with pytest.raises(ValueError):
        weekly_total_changes([1, 2], week_length=0)
