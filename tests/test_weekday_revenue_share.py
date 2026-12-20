import pytest

from ytagent.revenue import weekday_revenue_share, weekend_revenue_share


def test_share_per_weekday():
    shares = weekday_revenue_share([1.0, 1.0, 2.0, 2.0, 2.0, 3.0, 5.0])
    assert shares["Monday"] == 6.25
    assert shares["Sunday"] == 31.25
    assert list(shares) == [
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
    ]


def test_weekend_shares_match_weekend_revenue_share():
    revenues = [1.0, 1.0, 2.0, 2.0, 2.0, 3.0, 5.0]
    shares = weekday_revenue_share(revenues)
    assert shares["Saturday"] + shares["Sunday"] == pytest.approx(weekend_revenue_share(revenues))


def test_respects_start_weekday():
    shares = weekday_revenue_share([3.0, 1.0], start_weekday=6)
    assert shares["Sunday"] == 75.0
    assert shares["Monday"] == 25.0


def test_no_revenue_gives_zero_shares():
    assert set(weekday_revenue_share([0.0, 0.0]).values()) == {0.0}


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        weekday_revenue_share([1.0], start_weekday=-1)
    with pytest.raises(ValueError):
        weekday_revenue_share([-2.0])
