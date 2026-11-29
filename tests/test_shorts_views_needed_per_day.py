import pytest

from ytagent.shorts import SHORTS_VIEWS_THRESHOLD, shorts_views_needed_per_day


def test_spreads_remaining_views_over_days():
    assert shorts_views_needed_per_day(8_000_000, 20) == 100_000


def test_rounds_up_partial_views():
    assert shorts_views_needed_per_day(SHORTS_VIEWS_THRESHOLD - 10, 3) == 4


def test_zero_once_threshold_met():
    assert shorts_views_needed_per_day(12_000_000, 5) == 0


@pytest.mark.parametrize("views, days", [(-1, 10), (100, 0)])
def test_rejects_bad_input(views, days):
    with pytest.raises(ValueError):
        shorts_views_needed_per_day(views, days)
