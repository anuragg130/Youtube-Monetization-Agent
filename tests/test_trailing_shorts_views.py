import pytest

from ytagent.shorts import is_shorts_eligible, trailing_shorts_views


def test_short_series_is_cumulative():
    assert trailing_shorts_views([10, 20, 30]) == [10, 30, 60]


def test_old_days_drop_out_of_window():
    totals = trailing_shorts_views([1] * 95)
    assert totals[89] == 90
    assert totals[-1] == 90


def test_last_value_feeds_eligibility():
    totals = trailing_shorts_views([120_000] * 90)
    assert totals[-1] == 10_800_000
    assert is_shorts_eligible(1_000, totals[-1])


def test_empty_and_negative():
    assert trailing_shorts_views([]) == []
    with pytest.raises(ValueError):
        trailing_shorts_views([5, -1])
