import pytest

from ytagent.engagement import breakout_view_share

VIDEOS = [
    {"title": "a", "views": 1_000},
    {"title": "b", "views": 1_000},
    {"title": "c", "views": 1_000},
    {"title": "viral", "views": 7_000},
]


def test_share_of_views_from_breakouts():
    assert breakout_view_share(VIDEOS) == pytest.approx(70.0)


def test_no_breakouts_gives_zero():
    assert breakout_view_share(VIDEOS, factor=10) == 0.0


def test_empty_or_viewless_catalogue():
    assert breakout_view_share([]) == 0.0
    assert breakout_view_share([{"title": "x", "views": 0}]) == 0.0


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        breakout_view_share(VIDEOS, factor=-1)
    with pytest.raises(ValueError):
        breakout_view_share([{"title": "x", "views": -5}])
