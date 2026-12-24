import pytest

from ytagent.engagement import top_videos_by_likes_per_thousand_views


def _video(title, likes, views):
    return {"title": title, "likes": likes, "views": views}


def test_well_liked_small_video_beats_large_one():
    videos = [_video("Viral", 2_000, 500_000), _video("Niche", 90, 1_500), _video("Recap", 300, 10_000)]
    assert top_videos_by_likes_per_thousand_views(videos, n=2) == [("Niche", 60.0), ("Recap", 30.0)]


def test_ties_break_alphabetically_and_unwatched_is_zero():
    videos = [_video("Teaser", 10, 1_000), _video("Short", 10, 1_000), _video("Upcoming", 0, 0)]
    assert top_videos_by_likes_per_thousand_views(videos) == [
        ("Short", 10.0),
        ("Teaser", 10.0),
        ("Upcoming", 0.0),
    ]


def test_empty_input():
    assert top_videos_by_likes_per_thousand_views([]) == []


def test_invalid_input_rejected():
    with pytest.raises(ValueError):
        top_videos_by_likes_per_thousand_views([_video("A", 1, 10)], n=0)
    with pytest.raises(ValueError):
        top_videos_by_likes_per_thousand_views([_video("A", -5, 10)])
    with pytest.raises(KeyError):
        top_videos_by_likes_per_thousand_views([{"title": "A", "likes": 3}])
