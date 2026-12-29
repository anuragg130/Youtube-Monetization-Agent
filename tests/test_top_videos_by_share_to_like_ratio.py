import pytest

from ytagent.engagement import top_videos_by_share_to_like_ratio


def _video(title, shares, likes):
    return {"title": title, "shares": shares, "likes": likes}


def test_most_shared_per_like_ranks_first():
    videos = [_video("Tutorial", 50, 100), _video("Vlog", 5, 500), _video("Meme", 90, 100)]
    assert top_videos_by_share_to_like_ratio(videos, n=2) == [("Meme", 90.0), ("Tutorial", 50.0)]


def test_ties_alphabetical_and_unliked_last():
    videos = [_video("Zeta", 10, 100), _video("Alpha", 20, 200), _video("New", 3, 0)]
    assert top_videos_by_share_to_like_ratio(videos) == [
        ("Alpha", 10.0),
        ("Zeta", 10.0),
        ("New", 0.0),
    ]


def test_empty_and_invalid_input():
    assert top_videos_by_share_to_like_ratio([]) == []
    with pytest.raises(ValueError):
        top_videos_by_share_to_like_ratio([_video("A", 1, 10)], n=0)
    with pytest.raises(ValueError):
        top_videos_by_share_to_like_ratio([_video("A", -1, 10)])
    with pytest.raises(KeyError):
        top_videos_by_share_to_like_ratio([{"title": "A", "shares": 3}])
