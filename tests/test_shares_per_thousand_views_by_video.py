import pytest

from ytagent.engagement import shares_per_thousand_views_by_video


def test_maps_each_title():
    videos = [
        {"title": "A", "shares": 25, "views": 5000},
        {"title": "B", "shares": 1, "views": 300},
    ]
    assert shares_per_thousand_views_by_video(videos) == {"A": 5.0, "B": 3.33}


def test_no_views_maps_to_zero():
    assert shares_per_thousand_views_by_video([{"title": "C", "shares": 0, "views": 0}]) == {"C": 0.0}


def test_empty_input():
    assert shares_per_thousand_views_by_video([]) == {}


def test_duplicate_titles_rejected():
    videos = [{"title": "A", "shares": 1, "views": 10}] * 2
    with pytest.raises(ValueError):
        shares_per_thousand_views_by_video(videos)


def test_negative_count_rejected():
    with pytest.raises(ValueError):
        shares_per_thousand_views_by_video([{"title": "A", "shares": -1, "views": 10}])


def test_missing_key_rejected():
    with pytest.raises(KeyError):
        shares_per_thousand_views_by_video([{"title": "A", "shares": 1}])
