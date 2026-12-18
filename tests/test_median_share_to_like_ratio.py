import pytest

from ytagent.engagement import median_share_to_like_ratio


def test_median_of_ratios():
    videos = [
        {"shares": 5, "likes": 100},
        {"shares": 20, "likes": 100},
        {"shares": 80, "likes": 100},
    ]
    assert median_share_to_like_ratio(videos) == 20.0


def test_even_count_averages_middle_pair():
    videos = [{"shares": 10, "likes": 100}, {"shares": 30, "likes": 100}]
    assert median_share_to_like_ratio(videos) == 20.0


def test_skips_unliked_videos():
    videos = [{"shares": 9, "likes": 0}, {"shares": 4, "likes": 50}]
    assert median_share_to_like_ratio(videos) == 8.0


def test_no_likes_returns_zero():
    assert median_share_to_like_ratio([{"shares": 3, "likes": 0}]) == 0.0
    assert median_share_to_like_ratio([]) == 0.0


def test_negative_counts_rejected():
    with pytest.raises(ValueError):
        median_share_to_like_ratio([{"shares": -1, "likes": 10}])


def test_missing_key_raises():
    with pytest.raises(KeyError):
        median_share_to_like_ratio([{"likes": 10}])
