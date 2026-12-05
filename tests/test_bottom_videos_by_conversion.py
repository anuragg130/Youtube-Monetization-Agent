import pytest

from ytagent.engagement import bottom_videos_by_conversion

VIDEOS = [
    {"title": "a", "new_subscribers": 5, "views": 1000},
    {"title": "b", "new_subscribers": 30, "views": 2000},
    {"title": "c", "new_subscribers": 0, "views": 0},
    {"title": "d", "new_subscribers": 0, "views": 40},
    {"title": "e", "new_subscribers": 10, "views": 2000},
]


def test_weakest_first_ties_keep_order():
    assert bottom_videos_by_conversion(VIDEOS, n=3) == [("d", 0.0), ("a", 5.0), ("e", 5.0)]


def test_min_views_filters_tiny_samples():
    titles = [title for title, _ in bottom_videos_by_conversion(VIDEOS, n=10, min_views=500)]
    assert titles == ["a", "e", "b"]


def test_rejects_bad_arguments():
    with pytest.raises(ValueError):
        bottom_videos_by_conversion(VIDEOS, n=0)
    with pytest.raises(ValueError):
        bottom_videos_by_conversion(VIDEOS, min_views=0)
    with pytest.raises(KeyError):
        bottom_videos_by_conversion([{"title": "x", "views": 10}])
