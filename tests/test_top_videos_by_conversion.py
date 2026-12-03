import pytest

from ytagent.engagement import top_videos_by_conversion


VIDEOS = [
    {"title": "a", "new_subscribers": 5, "views": 1000},
    {"title": "b", "new_subscribers": 30, "views": 2000},
    {"title": "c", "new_subscribers": 0, "views": 0},
    {"title": "d", "new_subscribers": 10, "views": 1000},
]


def test_ranks_by_subscribers_per_thousand_views():
    assert top_videos_by_conversion(VIDEOS, n=2) == [("b", 15.0), ("d", 10.0)]


def test_skips_unviewed_videos():
    titles = [title for title, _ in top_videos_by_conversion(VIDEOS, n=10)]
    assert titles == ["b", "d", "a"]


def test_invalid_n_rejected():
    with pytest.raises(ValueError):
        top_videos_by_conversion(VIDEOS, n=0)
