import pytest

from ytagent.engagement import bottom_videos_by_retention, top_videos_by_retention


def _video(title, watched, length):
    return {"title": title, "avg_view_duration_seconds": watched, "length_seconds": length}


def test_lowest_retention_first():
    videos = [_video("Tutorial", 300, 600), _video("Vlog", 60, 600), _video("Short", 50, 60)]
    assert bottom_videos_by_retention(videos, n=2) == [
        ("Vlog", pytest.approx(10.0)),
        ("Tutorial", pytest.approx(50.0)),
    ]


def test_ties_break_alphabetically():
    videos = [_video("B", 30, 120), _video("A", 30, 120), _video("C", 90, 120)]
    assert [title for title, _ in bottom_videos_by_retention(videos)] == ["A", "B", "C"]


def test_mirror_of_top_ranking_without_ties():
    videos = [_video("X", 10, 100), _video("Y", 40, 100), _video("Z", 70, 100)]
    assert bottom_videos_by_retention(videos) == list(reversed(top_videos_by_retention(videos)))


def test_empty_and_invalid_input():
    assert bottom_videos_by_retention([]) == []
    with pytest.raises(ValueError):
        bottom_videos_by_retention([_video("A", 10, 100)], n=0)
    with pytest.raises(ValueError):
        bottom_videos_by_retention([_video("A", 10, 100), _video("A", 20, 100)])
    with pytest.raises(KeyError):
        bottom_videos_by_retention([{"title": "A", "length_seconds": 100}])
