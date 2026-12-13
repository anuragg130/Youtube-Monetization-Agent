import pytest

from ytagent.engagement import breakout_videos

VIDEOS = [
    {"title": "a", "views": 1_000},
    {"title": "b", "views": 1_200},
    {"title": "c", "views": 900},
    {"title": "viral", "views": 50_000},
    {"title": "solid", "views": 4_000},
]


def test_flags_videos_above_median_multiple():
    assert breakout_videos(VIDEOS) == [("viral", 50_000), ("solid", 4_000)]


def test_higher_factor_is_stricter():
    assert breakout_videos(VIDEOS, factor=10) == [("viral", 50_000)]


def test_empty_or_zero_median_catalogue():
    assert breakout_videos([]) == []
    assert breakout_videos([{"title": "x", "views": 0}, {"title": "y", "views": 0}]) == []


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        breakout_videos(VIDEOS, factor=0)
    with pytest.raises(KeyError):
        breakout_videos([{"views": 10}])
