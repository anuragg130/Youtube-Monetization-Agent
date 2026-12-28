import pytest

from ytagent.engagement import bottom_videos_by_comments_per_thousand_views


def _video(title, comments, views):
    return {"title": title, "comments": comments, "views": views}


def test_quiet_popular_video_ranks_lowest():
    videos = [_video("Viral", 500, 500_000), _video("Q&A", 60, 2_000), _video("Recap", 50, 10_000)]
    assert bottom_videos_by_comments_per_thousand_views(videos, n=2) == [("Viral", 1.0), ("Recap", 5.0)]


def test_unwatched_first_and_ties_alphabetical():
    videos = [_video("Teaser", 4, 1_000), _video("Short", 4, 1_000), _video("Upcoming", 0, 0)]
    assert bottom_videos_by_comments_per_thousand_views(videos) == [
        ("Upcoming", 0.0),
        ("Short", 4.0),
        ("Teaser", 4.0),
    ]


def test_empty_and_invalid_input():
    assert bottom_videos_by_comments_per_thousand_views([]) == []
    with pytest.raises(ValueError):
        bottom_videos_by_comments_per_thousand_views([_video("A", 1, 10)], n=0)
    with pytest.raises(ValueError):
        bottom_videos_by_comments_per_thousand_views([_video("A", -5, 10)])
    with pytest.raises(KeyError):
        bottom_videos_by_comments_per_thousand_views([{"title": "A", "comments": 3}])
