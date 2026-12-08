import pytest

from ytagent.engagement import comments_per_thousand_views_by_video


def test_maps_each_title():
    videos = [
        {"title": "A", "comments": 40, "views": 8000},
        {"title": "B", "comments": 2, "views": 600},
    ]
    assert comments_per_thousand_views_by_video(videos) == {"A": 5.0, "B": 3.33}


def test_no_views_maps_to_zero():
    assert comments_per_thousand_views_by_video([{"title": "C", "comments": 0, "views": 0}]) == {"C": 0.0}


def test_empty_input():
    assert comments_per_thousand_views_by_video([]) == {}


def test_duplicate_titles_rejected():
    videos = [{"title": "A", "comments": 1, "views": 10}] * 2
    with pytest.raises(ValueError):
        comments_per_thousand_views_by_video(videos)


def test_negative_count_rejected():
    with pytest.raises(ValueError):
        comments_per_thousand_views_by_video([{"title": "A", "comments": -1, "views": 10}])


def test_missing_key_rejected():
    with pytest.raises(KeyError):
        comments_per_thousand_views_by_video([{"title": "A", "comments": 1}])
