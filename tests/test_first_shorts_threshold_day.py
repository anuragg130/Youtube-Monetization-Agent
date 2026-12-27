import pytest

from ytagent.shorts import first_shorts_threshold_day


def test_finds_first_day_reaching_default_threshold():
    daily = [2_000_000, 3_000_000, 4_000_000, 1_500_000, 500_000]
    assert first_shorts_threshold_day(daily) == 3


def test_views_outside_window_do_not_count():
    daily = [6_000_000] + [0] * 90 + [5_000_000]
    assert first_shorts_threshold_day(daily) is None


def test_custom_threshold_and_never_reached():
    assert first_shorts_threshold_day([100, 200, 300], threshold=300) == 1
    assert first_shorts_threshold_day([1, 2, 3]) is None
    assert first_shorts_threshold_day([]) is None


def test_invalid_input():
    with pytest.raises(ValueError):
        first_shorts_threshold_day([10], threshold=0)
    with pytest.raises(ValueError):
        first_shorts_threshold_day([10, -1])
