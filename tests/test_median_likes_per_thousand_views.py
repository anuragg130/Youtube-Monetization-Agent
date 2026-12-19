import pytest

from ytagent.engagement import median_likes_per_thousand_views


def test_median_of_per_video_rates():
    videos = [
        {"likes": 40, "views": 1000},
        {"likes": 120, "views": 2000},
        {"likes": 10, "views": 500},
    ]
    # Rates are 40.0, 60.0 and 20.0 per thousand views.
    assert median_likes_per_thousand_views(videos) == 40.0


def test_unwatched_videos_are_skipped():
    videos = [{"likes": 0, "views": 0}, {"likes": 25, "views": 1000}]
    assert median_likes_per_thousand_views(videos) == 25.0


def test_no_watched_videos_returns_zero():
    assert median_likes_per_thousand_views([]) == 0.0


def test_negative_counts_raise():
    with pytest.raises(ValueError):
        median_likes_per_thousand_views([{"likes": -3, "views": 10}])
