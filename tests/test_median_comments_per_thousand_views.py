import pytest

from ytagent.engagement import median_comments_per_thousand_views


def test_median_of_per_video_rates():
    videos = [
        {"comments": 5, "views": 1000},
        {"comments": 30, "views": 2000},
        {"comments": 2, "views": 500},
    ]
    # Rates are 5.0, 15.0 and 4.0 per thousand views.
    assert median_comments_per_thousand_views(videos) == 5.0


def test_unwatched_videos_are_skipped():
    videos = [{"comments": 0, "views": 0}, {"comments": 3, "views": 1000}]
    assert median_comments_per_thousand_views(videos) == 3.0


def test_no_watched_videos_returns_zero():
    assert median_comments_per_thousand_views([]) == 0.0
    assert median_comments_per_thousand_views([{"comments": 0, "views": 0}]) == 0.0


def test_negative_counts_raise():
    with pytest.raises(ValueError):
        median_comments_per_thousand_views([{"comments": -1, "views": 10}])
