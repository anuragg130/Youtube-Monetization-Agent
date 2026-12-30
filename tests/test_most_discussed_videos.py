import pytest

from ytagent.engagement import most_discussed_videos


def _video(title, likes, comments):
    return {"title": title, "likes": likes, "comments": comments}


def test_fewest_likes_per_comment_ranks_first():
    videos = [_video("Tutorial", 300, 10), _video("Debate", 100, 50), _video("Vlog", 800, 10)]
    assert most_discussed_videos(videos, n=2) == [("Debate", 2.0), ("Tutorial", 30.0)]


def test_uncommented_videos_excluded_and_ties_alphabetical():
    videos = [_video("Zeta", 40, 4), _video("Alpha", 20, 2), _video("Quiet", 90, 0)]
    assert most_discussed_videos(videos) == [("Alpha", 10.0), ("Zeta", 10.0)]


def test_comments_without_likes_rank_as_most_discussed():
    videos = [_video("Controversial", 0, 25), _video("Calm", 50, 5)]
    assert most_discussed_videos(videos) == [("Controversial", 0.0), ("Calm", 10.0)]


def test_empty_and_invalid_input():
    assert most_discussed_videos([]) == []
    with pytest.raises(ValueError):
        most_discussed_videos([_video("A", 10, 1)], n=0)
    with pytest.raises(ValueError):
        most_discussed_videos([_video("A", 10, -1)])
    with pytest.raises(KeyError):
        most_discussed_videos([{"title": "A", "likes": 3}])
