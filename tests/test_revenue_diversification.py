import pytest

from ytagent.revenue import revenue_diversification


def test_single_source_is_not_diversified():
    assert revenue_diversification({"ads": 120.0}) == 0.0


def test_equal_sources():
    assert revenue_diversification({"ads": 50.0, "memberships": 50.0}) == 0.5
    assert revenue_diversification({"a": 1, "b": 1, "c": 1, "d": 1}) == 0.75


def test_uneven_sources():
    # shares 0.8 and 0.2 -> 1 - (0.64 + 0.04)
    assert revenue_diversification({"ads": 80.0, "super_chat": 20.0}) == pytest.approx(0.32)


def test_zero_total():
    assert revenue_diversification({"ads": 0.0, "memberships": 0.0}) == 0.0


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        revenue_diversification({})
    with pytest.raises(ValueError):
        revenue_diversification({"ads": -1.0})
