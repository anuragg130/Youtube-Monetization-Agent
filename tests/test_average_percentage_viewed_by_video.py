import pytest

from ytagent.engagement import average_percentage_viewed_by_video


def test_maps_each_title():
    videos = [
        {"title": "A", "avg_view_duration_seconds": 90, "length_seconds": 300},
        {"title": "B", "avg_view_duration_seconds": 50, "length_seconds": 60},
    ]
    assert average_percentage_viewed_by_video(videos) == {"A": 30.0, "B": 83.3}


def test_rewatches_capped_at_100():
    videos = [{"title": "Loop", "avg_view_duration_seconds": 45, "length_seconds": 30}]
    assert average_percentage_viewed_by_video(videos) == {"Loop": 100.0}


def test_empty_input():
    assert average_percentage_viewed_by_video([]) == {}


def test_duplicate_titles_rejected():
    videos = [{"title": "A", "avg_view_duration_seconds": 1, "length_seconds": 10}] * 2
    with pytest.raises(ValueError):
        average_percentage_viewed_by_video(videos)


def test_zero_length_rejected():
    with pytest.raises(ValueError):
        average_percentage_viewed_by_video([{"title": "A", "avg_view_duration_seconds": 1, "length_seconds": 0}])
