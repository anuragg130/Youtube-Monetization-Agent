import pytest

from ytagent.engagement import top_videos_by_retention


def _video(title, watched, length=100):
    return {"title": title, "avg_view_duration_seconds": watched, "length_seconds": length}


def test_returns_highest_retention_first():
    videos = [_video("A", 30), _video("B", 70), _video("C", 55), _video("D", 10)]
    assert top_videos_by_retention(videos, n=2) == [("B", 70.0), ("C", 55.0)]


def test_ties_break_alphabetically():
    videos = [_video("Z", 40), _video("M", 40), _video("A", 20)]
    assert top_videos_by_retention(videos) == [("M", 40.0), ("Z", 40.0), ("A", 20.0)]


def test_n_larger_than_input_and_empty():
    assert top_videos_by_retention([_video("A", 50)], n=5) == [("A", 50.0)]
    assert top_videos_by_retention([]) == []


def test_invalid_n_rejected():
    with pytest.raises(ValueError):
        top_videos_by_retention([_video("A", 50)], n=0)
