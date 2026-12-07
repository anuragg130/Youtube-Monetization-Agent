import pytest

from ytagent.engagement import share_to_like_ratios_by_video


def test_maps_each_title():
    videos = [
        {"title": "A", "shares": 15, "likes": 300},
        {"title": "B", "shares": 1, "likes": 3},
    ]
    assert share_to_like_ratios_by_video(videos) == {"A": 5.0, "B": 33.33}


def test_no_likes_maps_to_zero():
    assert share_to_like_ratios_by_video([{"title": "C", "shares": 4, "likes": 0}]) == {"C": 0.0}


def test_empty_input():
    assert share_to_like_ratios_by_video([]) == {}


def test_duplicate_titles_rejected():
    videos = [{"title": "A", "shares": 1, "likes": 1}] * 2
    with pytest.raises(ValueError):
        share_to_like_ratios_by_video(videos)


def test_negative_count_rejected():
    with pytest.raises(ValueError):
        share_to_like_ratios_by_video([{"title": "A", "shares": -1, "likes": 1}])
