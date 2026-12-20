import pytest

from ytagent.engagement import engagement_rank

VIDEOS = [
    {"title": "intro", "likes": 50, "comments": 10, "views": 1000},   # 6.0%
    {"title": "vlog", "likes": 20, "comments": 0, "views": 1000},     # 2.0%
    {"title": "tutorial", "likes": 90, "comments": 10, "views": 1000},  # 10.0%
]


def test_rank_out_of_total():
    assert engagement_rank(VIDEOS, "tutorial") == (1, 3)
    assert engagement_rank(VIDEOS, "intro") == (2, 3)
    assert engagement_rank(VIDEOS, "vlog") == (3, 3)


def test_ties_share_best_rank():
    videos = VIDEOS + [{"title": "repeat", "likes": 100, "comments": 0, "views": 1000}]
    assert engagement_rank(videos, "repeat") == (1, 4)
    assert engagement_rank(videos, "tutorial") == (1, 4)
    assert engagement_rank(videos, "intro") == (3, 4)


def test_unknown_title_raises():
    with pytest.raises(KeyError):
        engagement_rank(VIDEOS, "missing")
