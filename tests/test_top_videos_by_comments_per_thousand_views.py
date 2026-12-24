import pytest

from ytagent.engagement import top_videos_by_comments_per_thousand_views


def _video(title, comments, views):
    return {"title": title, "comments": comments, "views": views}


def test_discussion_heavy_video_ranks_first():
    videos = [_video("Tutorial", 40, 80_000), _video("Debate", 30, 2_000), _video("Vlog", 25, 10_000)]
    assert top_videos_by_comments_per_thousand_views(videos, n=2) == [("Debate", 15.0), ("Vlog", 2.5)]


def test_ties_break_alphabetically_and_unwatched_is_zero():
    videos = [_video("Beta", 4, 1_000), _video("Alpha", 4, 1_000), _video("Draft", 0, 0)]
    assert top_videos_by_comments_per_thousand_views(videos) == [
        ("Alpha", 4.0),
        ("Beta", 4.0),
        ("Draft", 0.0),
    ]


def test_n_larger_than_catalogue_returns_all():
    assert top_videos_by_comments_per_thousand_views([_video("Only", 1, 500)], n=10) == [("Only", 2.0)]


def test_invalid_input_rejected():
    with pytest.raises(ValueError):
        top_videos_by_comments_per_thousand_views([_video("A", 1, 10)], n=0)
    with pytest.raises(ValueError):
        top_videos_by_comments_per_thousand_views([_video("A", 1, 10), _video("A", 2, 20)])
    with pytest.raises(KeyError):
        top_videos_by_comments_per_thousand_views([{"title": "A", "views": 10}])
