import pytest

from ytagent.engagement import median_shares_per_thousand_views


def test_median_of_per_video_rates():
    videos = [
        {"shares": 4, "views": 1000},
        {"shares": 30, "views": 2000},
        {"shares": 1, "views": 500},
    ]
    # Rates are 4.0, 15.0 and 2.0 per thousand views.
    assert median_shares_per_thousand_views(videos) == 4.0


def test_even_count_averages_middle_rates():
    videos = [{"shares": 2, "views": 1000}, {"shares": 6, "views": 1000}]
    assert median_shares_per_thousand_views(videos) == 4.0


def test_unwatched_videos_are_skipped():
    videos = [{"shares": 0, "views": 0}, {"shares": 5, "views": 1000}]
    assert median_shares_per_thousand_views(videos) == 5.0


def test_no_watched_videos_returns_zero():
    assert median_shares_per_thousand_views([]) == 0.0


def test_missing_and_negative_counts_raise():
    with pytest.raises(KeyError):
        median_shares_per_thousand_views([{"views": 10}])
    with pytest.raises(ValueError):
        median_shares_per_thousand_views([{"shares": -1, "views": 10}])
