import pytest

from ytagent.engagement import likes_per_thousand_views_by_video


def test_maps_each_title():
    videos = [
        {"title": "A", "likes": 400, "views": 8000},
        {"title": "B", "likes": 20, "views": 600},
    ]
    assert likes_per_thousand_views_by_video(videos) == {"A": 50.0, "B": 33.33}


def test_no_views_maps_to_zero():
    assert likes_per_thousand_views_by_video([{"title": "C", "likes": 0, "views": 0}]) == {"C": 0.0}


def test_duplicate_titles_rejected():
    videos = [{"title": "A", "likes": 1, "views": 10}] * 2
    with pytest.raises(ValueError):
        likes_per_thousand_views_by_video(videos)


def test_missing_key_rejected():
    with pytest.raises(KeyError):
        likes_per_thousand_views_by_video([{"title": "A", "views": 10}])
