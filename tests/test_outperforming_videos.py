import pytest

from ytagent.engagement import outperforming_videos

VIDEOS = [
    {"title": "steady", "likes": 40, "comments": 10, "views": 1000},
    {"title": "hit", "likes": 180, "comments": 20, "views": 1000},
    {"title": "flop", "likes": 5, "comments": 0, "views": 1000},
    {"title": "draft", "likes": 0, "comments": 0, "views": 0},
]


def test_flags_videos_well_above_channel_rate():
    # channel rate = 255 / 3000 = 8.5%; cutoff at 1.5x = 12.75%
    assert outperforming_videos(VIDEOS) == [("hit", pytest.approx(20.0))]


def test_lower_threshold_includes_more_sorted_highest_first():
    titles = [title for title, _ in outperforming_videos(VIDEOS, threshold=0.5)]
    assert titles == ["hit", "steady"]


def test_rejects_negative_threshold():
    with pytest.raises(ValueError):
        outperforming_videos(VIDEOS, threshold=-1)
