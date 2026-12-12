import pytest

from ytagent.revenue import average_dry_streak


def test_averages_each_dry_run():
    assert average_dry_streak([3.0, 0.0, 0.0, 2.0, 0.0]) == 1.5


def test_rounds_to_two_decimals():
    assert average_dry_streak([0.0, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0]) == 2.0
    assert average_dry_streak([0.0, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0, 1.0]) == 1.67


def test_no_dry_days_gives_zero():
    assert average_dry_streak([1.0, 2.5]) == 0.0
    assert average_dry_streak([]) == 0.0


def test_negative_revenue_rejected():
    with pytest.raises(ValueError):
        average_dry_streak([1.0, -0.5])
