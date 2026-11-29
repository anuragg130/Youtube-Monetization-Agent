import pytest

from ytagent.revenue import days_for_revenue_share


def test_single_viral_day_dominates():
    assert days_for_revenue_share([1.0, 1.0, 8.0]) == 1


def test_even_income_needs_half_the_days():
    assert days_for_revenue_share([2.0] * 10) == 5


def test_full_share_counts_every_earning_day():
    assert days_for_revenue_share([3.0, 0.0, 1.0], share=100) == 2


def test_no_revenue_returns_zero():
    assert days_for_revenue_share([0.0, 0.0]) == 0
    assert days_for_revenue_share([]) == 0


@pytest.mark.parametrize("share", [0, -5, 101])
def test_rejects_invalid_share(share):
    with pytest.raises(ValueError):
        days_for_revenue_share([1.0], share=share)


def test_rejects_negative_revenue():
    with pytest.raises(ValueError):
        days_for_revenue_share([1.0, -1.0])
