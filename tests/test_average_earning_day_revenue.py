import pytest

from ytagent.revenue import average_earning_day_revenue, earning_day_share


def test_ignores_zero_days():
    assert average_earning_day_revenue([0.0, 4.0, 0.0, 6.0]) == 5.0


def test_rounds_to_cents():
    assert average_earning_day_revenue([1.0, 1.0, 2.0]) == 1.33


def test_no_earning_days_gives_zero():
    assert average_earning_day_revenue([]) == 0.0
    assert average_earning_day_revenue([0.0, 0.0]) == 0.0


def test_reconstructs_total_with_earning_share():
    revenues = [0.0, 3.0, 5.0, 0.0]
    share = earning_day_share(revenues) / 100
    assert average_earning_day_revenue(revenues) * share * len(revenues) == pytest.approx(sum(revenues))


def test_rejects_negative_amount():
    with pytest.raises(ValueError):
        average_earning_day_revenue([2.0, -1.0])
