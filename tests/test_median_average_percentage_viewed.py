import pytest

from ytagent.engagement import median_average_percentage_viewed


def test_median_of_per_video_retention():
    videos = [
        {"avg_view_duration_seconds": 30, "length_seconds": 100},
        {"avg_view_duration_seconds": 90, "length_seconds": 120},
        {"avg_view_duration_seconds": 50, "length_seconds": 100},
    ]
    # Retention is 30%, 75% and 50%.
    assert median_average_percentage_viewed(videos) == 50.0


def test_even_count_averages_middle_values():
    videos = [
        {"avg_view_duration_seconds": 40, "length_seconds": 100},
        {"avg_view_duration_seconds": 60, "length_seconds": 100},
    ]
    assert median_average_percentage_viewed(videos) == 50.0


def test_rewatches_are_capped_at_100():
    videos = [
        {"avg_view_duration_seconds": 300, "length_seconds": 100},
        {"avg_view_duration_seconds": 200, "length_seconds": 100},
        {"avg_view_duration_seconds": 80, "length_seconds": 100},
    ]
    assert median_average_percentage_viewed(videos) == 100.0


def test_empty_returns_zero():
    assert median_average_percentage_viewed([]) == 0.0


def test_missing_and_invalid_values_raise():
    with pytest.raises(KeyError):
        median_average_percentage_viewed([{"length_seconds": 100}])
    with pytest.raises(ValueError):
        median_average_percentage_viewed([{"avg_view_duration_seconds": 10, "length_seconds": 0}])
