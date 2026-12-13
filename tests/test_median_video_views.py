import pytest

from ytagent.engagement import median_video_views


def test_median_ignores_breakout_video():
    videos = [{"views": 900}, {"views": 1_100}, {"views": 1_000}, {"views": 250_000}, {"views": 1_050}]
    assert median_video_views(videos) == 1_050.0


def test_even_count_averages_middle_pair():
    assert median_video_views([{"views": 10}, {"views": 20}]) == 15.0


def test_empty_catalogue():
    assert median_video_views([]) == 0.0


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        median_video_views([{"views": -5}])
    with pytest.raises(KeyError):
        median_video_views([{"likes": 3}])
