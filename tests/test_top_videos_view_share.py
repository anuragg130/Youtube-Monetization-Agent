import pytest

from ytagent.engagement import top_videos_view_share


def test_share_of_top_two():
    videos = [{"views": 600}, {"views": 100}, {"views": 300}]
    assert top_videos_view_share(videos, n=2) == 90.0


def test_n_larger_than_catalogue_is_full_share():
    assert top_videos_view_share([{"views": 5}, {"views": 5}], n=10) == 100.0


def test_no_views_returns_zero():
    assert top_videos_view_share([{"views": 0}], n=1) == 0.0
    assert top_videos_view_share([], n=1) == 0.0


@pytest.mark.parametrize("videos,n", [([{"views": 1}], 0), ([{"views": -1}], 1)])
def test_rejects_invalid_input(videos, n):
    with pytest.raises(ValueError):
        top_videos_view_share(videos, n=n)
