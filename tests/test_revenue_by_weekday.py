import pytest

from ytagent.revenue import revenue_by_weekday


def test_wraps_across_weeks():
    totals = revenue_by_weekday([1.0] * 8)
    assert totals["Monday"] == 2.0
    assert totals["Sunday"] == 1.0
    assert sum(totals.values()) == 8.0


def test_start_weekday_offsets_days():
    totals = revenue_by_weekday([5.0, 3.5], start_weekday=5)
    assert totals["Saturday"] == 5.0
    assert totals["Sunday"] == 3.5
    assert totals["Monday"] == 0.0


def test_lists_all_days_in_order():
    assert list(revenue_by_weekday([])) == [
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
    ]


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        revenue_by_weekday([1.0], start_weekday=7)
    with pytest.raises(ValueError):
        revenue_by_weekday([1.0, -1.0])
