import pytest

from ytagent.engagement import engagement_rate_spread


def _video(title, likes, comments, views):
    return {"title": title, "likes": likes, "comments": comments, "views": views}


def test_spread_between_best_and_worst():
    videos = [_video("a", 90, 10, 1000), _video("b", 20, 5, 1000), _video("c", 40, 10, 1000)]
    # 10.0% vs 2.5%
    assert engagement_rate_spread(videos) == 7.5


def test_unviewed_videos_ignored():
    videos = [_video("a", 50, 0, 1000), _video("b", 0, 0, 0)]
    assert engagement_rate_spread(videos) == 0.0


def test_empty_input():
    assert engagement_rate_spread([]) == 0.0


def test_duplicate_titles_rejected():
    with pytest.raises(ValueError):
        engagement_rate_spread([_video("a", 1, 0, 10), _video("a", 2, 0, 10)])
