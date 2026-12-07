import pytest

from ytagent.engagement import like_to_comment_ratios_by_video


def test_maps_each_title():
    videos = [
        {"title": "A", "likes": 120, "comments": 30},
        {"title": "B", "likes": 10, "comments": 3},
    ]
    assert like_to_comment_ratios_by_video(videos) == {"A": 4.0, "B": 3.33}


def test_no_comments_maps_to_zero():
    assert like_to_comment_ratios_by_video([{"title": "C", "likes": 5, "comments": 0}]) == {"C": 0.0}


def test_empty_input():
    assert like_to_comment_ratios_by_video([]) == {}


def test_duplicate_titles_rejected():
    videos = [{"title": "A", "likes": 1, "comments": 1}] * 2
    with pytest.raises(ValueError):
        like_to_comment_ratios_by_video(videos)


def test_missing_key_raises():
    with pytest.raises(KeyError):
        like_to_comment_ratios_by_video([{"title": "A", "likes": 1}])
