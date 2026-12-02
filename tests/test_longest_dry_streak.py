import pytest

from ytagent.revenue import longest_dry_streak


def test_longest_run_of_zero_days():
    assert longest_dry_streak([3.0, 0.0, 0.0, 2.0, 0.0]) == 2


def test_no_dry_days():
    assert longest_dry_streak([1.0, 2.5, 0.4]) == 0


def test_all_dry_and_empty():
    assert longest_dry_streak([0.0, 0.0, 0.0]) == 3
    assert longest_dry_streak([]) == 0


def test_negative_revenue_rejected():
    with pytest.raises(ValueError):
        longest_dry_streak([1.0, -0.5])
