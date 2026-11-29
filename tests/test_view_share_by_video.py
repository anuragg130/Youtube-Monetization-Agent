import pytest

from ytagent.engagement import view_share_by_video


def test_shares_of_total_views():
    videos = [{"title": "a", "views": 600}, {"title": "b", "views": 300}, {"title": "c", "views": 100}]
    assert view_share_by_video(videos) == {"a": 60.0, "b": 30.0, "c": 10.0}


def test_no_views_gives_zero_shares():
    assert view_share_by_video([{"title": "a", "views": 0}]) == {"a": 0.0}


def test_empty_catalogue():
    assert view_share_by_video([]) == {}


def test_rejects_duplicate_titles_and_negative_views():
    with pytest.raises(ValueError):
        view_share_by_video([{"title": "a", "views": 1}, {"title": "a", "views": 2}])
    with pytest.raises(ValueError):
        view_share_by_video([{"title": "a", "views": -1}])


def test_missing_views_key():
    with pytest.raises(KeyError):
        view_share_by_video([{"title": "a"}])
