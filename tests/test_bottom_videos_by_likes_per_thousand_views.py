import pytest

from ytagent.engagement import bottom_videos_by_likes_per_thousand_views


def _video(title, likes, views):
    return {"title": title, "likes": likes, "views": views}


def test_big_but_unliked_video_ranks_lowest():
    videos = [_video("Viral", 2_000, 500_000), _video("Niche", 90, 1_500), _video("Recap", 300, 10_000)]
    assert bottom_videos_by_likes_per_thousand_views(videos, n=2) == [("Viral", 4.0), ("Recap", 30.0)]


def test_unwatched_first_and_ties_alphabetical():
    videos = [_video("Teaser", 10, 1_000), _video("Short", 10, 1_000), _video("Upcoming", 0, 0)]
    assert bottom_videos_by_likes_per_thousand_views(videos) == [
        ("Upcoming", 0.0),
        ("Short", 10.0),
        ("Teaser", 10.0),
    ]


def test_empty_and_invalid_input():
    assert bottom_videos_by_likes_per_thousand_views([]) == []
    with pytest.raises(ValueError):
        bottom_videos_by_likes_per_thousand_views([_video("A", 1, 10)], n=0)
    with pytest.raises(ValueError):
        bottom_videos_by_likes_per_thousand_views([_video("A", -5, 10)])
    with pytest.raises(KeyError):
        bottom_videos_by_likes_per_thousand_views([{"title": "A", "likes": 3}])
