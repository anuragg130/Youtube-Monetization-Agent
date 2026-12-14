import pytest

from ytagent.engagement import low_view_share


def _video(title, views):
    return {"title": title, "views": views}


def test_share_of_low_view_uploads():
    videos = [_video("a", 1_000), _video("b", 1_200), _video("c", 100), _video("d", 900), _video("e", 200)]
    assert low_view_share(videos) == pytest.approx(40.0)


def test_no_low_view_uploads():
    videos = [_video("a", 500), _video("b", 600), _video("c", 700)]
    assert low_view_share(videos) == 0.0


def test_empty_catalogue():
    assert low_view_share([]) == 0.0


def test_rejects_bad_factor():
    with pytest.raises(ValueError):
        low_view_share([_video("a", 10)], factor=2)
