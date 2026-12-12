import pytest

from ytagent.shorts import shorts_views_surplus


def test_surplus_above_threshold():
    assert shorts_views_surplus(12_500_000) == 2_500_000


def test_zero_at_or_below_threshold():
    assert shorts_views_surplus(10_000_000) == 0
    assert shorts_views_surplus(4_000_000) == 0


def test_negative_views_rejected():
    with pytest.raises(ValueError):
        shorts_views_surplus(-1)
