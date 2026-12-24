import pytest

from ytagent.engagement import top_videos_by_shares_per_thousand_views


def _video(title, shares, views):
    return {"title": title, "shares": shares, "views": views}


def test_small_video_shared_widely_ranks_first():
    videos = [_video("Big", 50, 100_000), _video("Small", 20, 1_000), _video("Mid", 30, 10_000)]
    assert top_videos_by_shares_per_thousand_views(videos, n=2) == [("Small", 20.0), ("Mid", 3.0)]


def test_ties_break_alphabetically_and_unwatched_is_zero():
    videos = [_video("Z", 5, 1_000), _video("A", 5, 1_000), _video("New", 0, 0)]
    assert top_videos_by_shares_per_thousand_views(videos) == [("A", 5.0), ("Z", 5.0), ("New", 0.0)]


def test_empty_input():
    assert top_videos_by_shares_per_thousand_views([]) == []


def test_invalid_input_rejected():
    with pytest.raises(ValueError):
        top_videos_by_shares_per_thousand_views([_video("A", 1, 10)], n=0)
    with pytest.raises(ValueError):
        top_videos_by_shares_per_thousand_views([_video("A", -1, 10)])
    with pytest.raises(KeyError):
        top_videos_by_shares_per_thousand_views([{"title": "A", "views": 10}])
