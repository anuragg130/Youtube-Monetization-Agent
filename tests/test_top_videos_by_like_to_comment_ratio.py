import pytest

from ytagent.engagement import top_videos_by_like_to_comment_ratio


def _video(title, likes, comments):
    return {"title": title, "likes": likes, "comments": comments}


def test_most_likes_per_comment_ranks_first():
    videos = [_video("Tutorial", 300, 10), _video("Debate", 100, 50), _video("Vlog", 800, 10)]
    assert top_videos_by_like_to_comment_ratio(videos, n=2) == [("Vlog", 80.0), ("Tutorial", 30.0)]


def test_ties_alphabetical_and_uncommented_last():
    videos = [_video("Zeta", 40, 4), _video("Alpha", 20, 2), _video("Quiet", 90, 0)]
    assert top_videos_by_like_to_comment_ratio(videos) == [
        ("Alpha", 10.0),
        ("Zeta", 10.0),
        ("Quiet", 0.0),
    ]


def test_empty_and_invalid_input():
    assert top_videos_by_like_to_comment_ratio([]) == []
    with pytest.raises(ValueError):
        top_videos_by_like_to_comment_ratio([_video("A", 10, 1)], n=0)
    with pytest.raises(ValueError):
        top_videos_by_like_to_comment_ratio([_video("A", -1, 1)])
    with pytest.raises(KeyError):
        top_videos_by_like_to_comment_ratio([{"title": "A", "likes": 3}])
