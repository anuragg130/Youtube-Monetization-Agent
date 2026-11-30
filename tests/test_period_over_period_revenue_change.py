import pytest

from ytagent.revenue import period_over_period_revenue_change


def test_doubling_between_periods():
    assert period_over_period_revenue_change([1, 1, 2, 2], window=2) == 100.0


def test_uses_only_last_two_periods():
    revenues = [50, 50, 4, 4, 3, 3]
    assert period_over_period_revenue_change(revenues, window=2) == -25.0


@pytest.mark.parametrize(
    "revenues, window",
    [([1, 2, 3], 2), ([1, 1], 0), ([0, 0, 1, 1], 2), ([1, -1, 1, 1], 2)],
)
def test_rejects_invalid_input(revenues, window):
    with pytest.raises(ValueError):
        period_over_period_revenue_change(revenues, window=window)
