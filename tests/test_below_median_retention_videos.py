import pytest

from ytagent.engagement import below_median_retention_videos


def _video(title, watched, length=100):
    return {"title": title, "avg_view_duration_seconds": watched, "length_seconds": length}


def test_flags_videos_well_below_median():
    videos = [_video("A", 50), _video("B", 48), _video("C", 30), _video("D", 52), _video("E", 20)]
    # median retention is 48.0; C (30) and E (20) trail it by more than 10 points
    assert below_median_retention_videos(videos) == [("E", 20.0), ("C", 30.0)]


def test_margin_is_exclusive():
    videos = [_video("A", 50), _video("B", 40), _video("C", 60)]
    assert below_median_retention_videos(videos, margin=10) == []
    assert below_median_retention_videos(videos, margin=9.9) == [("B", 40.0)]


def test_empty_input():
    assert below_median_retention_videos([]) == []


def test_negative_margin_rejected():
    with pytest.raises(ValueError):
        below_median_retention_videos([_video("A", 50)], margin=-1)


def test_duplicate_titles_rejected():
    with pytest.raises(ValueError):
        below_median_retention_videos([_video("A", 50), _video("A", 40)])
