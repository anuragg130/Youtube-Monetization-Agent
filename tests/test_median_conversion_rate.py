import pytest

from ytagent.engagement import median_conversion_rate


def _video(new_subscribers, views):
    return {"new_subscribers": new_subscribers, "views": views}


def test_median_of_per_video_rates():
    # 2.0, 5.0 and 50.0 subscribers per 1k views
    videos = [_video(2, 1000), _video(10, 2000), _video(500, 10000)]
    assert median_conversion_rate(videos) == 5.0


def test_unviewed_videos_skipped():
    videos = [_video(4, 1000), _video(0, 0)]
    assert median_conversion_rate(videos) == 4.0


def test_no_views_returns_zero():
    assert median_conversion_rate([]) == 0.0
    assert median_conversion_rate([_video(0, 0)]) == 0.0


def test_negative_counts_rejected():
    with pytest.raises(ValueError):
        median_conversion_rate([_video(-1, 100)])
