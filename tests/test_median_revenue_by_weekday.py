import pytest

from ytagent.revenue import median_revenue_by_weekday


def test_median_ignores_one_viral_day():
    # Three Mondays: 2, 3 and a viral 50 -> median 3, not the mean of 18.33.
    revenues = [2.0] + [1.0] * 6 + [3.0] + [1.0] * 6 + [50.0]
    assert median_revenue_by_weekday(revenues)["Monday"] == 3.0


def test_start_weekday_and_missing_days():
    result = median_revenue_by_weekday([4.0, 6.0], start_weekday=5)
    assert result == {"Saturday": 4.0, "Sunday": 6.0}


def test_even_count_averages_middle_values():
    result = median_revenue_by_weekday([1.0] + [0.0] * 6 + [2.0])
    assert result["Monday"] == 1.5


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        median_revenue_by_weekday([])
    with pytest.raises(ValueError):
        median_revenue_by_weekday([1.0], start_weekday=-1)
    with pytest.raises(ValueError):
        median_revenue_by_weekday([1.0, -2.0])
