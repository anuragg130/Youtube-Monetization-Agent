import pytest

from ytagent.engagement import bottom_videos_by_engagement

VIDEOS = [
    {"title": "a", "likes": 50, "comments": 10, "views": 1000},
    {"title": "b", "likes": 5, "comments": 0, "views": 1000},
    {"title": "c", "likes": 20, "comments": 0, "views": 1000},
    {"title": "d", "likes": 0, "comments": 0, "views": 0},
]


def test_lowest_first_and_skips_unwatched():
    assert bottom_videos_by_engagement(VIDEOS, n=2) == [("b", 0.5), ("c", 2.0)]


def test_n_larger_than_list():
    assert [t for t, _ in bottom_videos_by_engagement(VIDEOS, n=10)] == ["b", "c", "a"]


def test_rejects_bad_n():
    with pytest.raises(ValueError):
        bottom_videos_by_engagement(VIDEOS, n=0)
