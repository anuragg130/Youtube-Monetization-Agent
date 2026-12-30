import pytest

from ytagent.engagement import silent_videos


def _video(title, views, comments):
    return {"title": title, "views": views, "comments": comments}


def test_watched_uncommented_videos_ranked_by_views():
    videos = [
        _video("Intro", 500, 0),
        _video("Q&A", 900, 12),
        _video("Recap", 1200, 0),
        _video("Teaser", 500, 0),
    ]
    assert silent_videos(videos) == [("Recap", 1200), ("Intro", 500), ("Teaser", 500)]


def test_unwatched_videos_are_skipped():
    assert silent_videos([_video("Draft", 0, 0), _video("Live", 10, 1)]) == []


def test_empty_and_invalid_input():
    assert silent_videos([]) == []
    with pytest.raises(ValueError):
        silent_videos([_video("A", 10, 0), _video("A", 20, 0)])
    with pytest.raises(ValueError):
        silent_videos([_video("A", -1, 0)])
    with pytest.raises(KeyError):
        silent_videos([{"title": "A", "views": 3}])
