import pytest

from ytagent.engagement import low_view_videos


def _video(title, views):
    return {"title": title, "views": views}


def test_flags_uploads_well_below_median():
    videos = [_video("a", 1_000), _video("b", 1_200), _video("c", 100), _video("d", 900), _video("e", 200)]
    assert low_view_videos(videos) == [("c", 100), ("e", 200)]


def test_custom_factor_and_tie_order():
    videos = [_video("z", 400), _video("y", 400), _video("x", 1_000), _video("w", 1_000), _video("v", 1_000)]
    assert low_view_videos(videos, factor=0.5) == [("y", 400), ("z", 400)]


def test_empty_or_zero_median_catalogue():
    assert low_view_videos([]) == []
    assert low_view_videos([_video("a", 0), _video("b", 0), _video("c", 5)]) == []


@pytest.mark.parametrize("factor", [0, -0.5, 1.5])
def test_rejects_bad_factor(factor):
    with pytest.raises(ValueError):
        low_view_videos([_video("a", 10)], factor=factor)


def test_rejects_missing_title():
    with pytest.raises(KeyError):
        low_view_videos([{"views": 10}])
