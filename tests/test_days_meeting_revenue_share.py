import pytest

from ytagent.revenue import days_meeting_revenue_share, earning_day_share


def test_share_of_days_at_or_above_threshold():
    assert days_meeting_revenue_share([0.0, 4.0, 6.0, 10.0], 5.0) == 50.0
    assert days_meeting_revenue_share([5.0, 5.0, 1.0], 5.0) == 66.7


def test_tiny_threshold_matches_earning_day_share():
    revenues = [0.0, 2.0, 0.0, 3.0]
    assert days_meeting_revenue_share(revenues, 0.01) == earning_day_share(revenues)


def test_empty_series_and_bad_input():
    assert days_meeting_revenue_share([], 1.0) == 0.0
    with pytest.raises(ValueError):
        days_meeting_revenue_share([1.0], -1.0)
    with pytest.raises(ValueError):
        days_meeting_revenue_share([-1.0], 1.0)
