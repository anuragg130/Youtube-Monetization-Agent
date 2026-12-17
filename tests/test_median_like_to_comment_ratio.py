import pytest

from ytagent.engagement import median_like_to_comment_ratio


def test_median_of_ratios():
    videos = [
        {"likes": 100, "comments": 10},
        {"likes": 40, "comments": 10},
        {"likes": 900, "comments": 10},
    ]
    assert median_like_to_comment_ratio(videos) == 10.0


def test_skips_uncommented_videos():
    videos = [{"likes": 50, "comments": 0}, {"likes": 30, "comments": 10}, {"likes": 50, "comments": 10}]
    assert median_like_to_comment_ratio(videos) == 4.0


def test_no_comments_returns_zero():
    assert median_like_to_comment_ratio([{"likes": 5, "comments": 0}]) == 0.0
    assert median_like_to_comment_ratio([]) == 0.0


def test_negative_counts_rejected():
    with pytest.raises(ValueError):
        median_like_to_comment_ratio([{"likes": -1, "comments": 2}])


def test_missing_key_raises():
    with pytest.raises(KeyError):
        median_like_to_comment_ratio([{"likes": 1}])
