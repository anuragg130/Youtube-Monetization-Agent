import pytest

from ytagent.engagement import view_gini


def test_even_views_score_zero():
    assert view_gini([{"views": 500}, {"views": 500}, {"views": 500}]) == 0.0


def test_concentrated_views_score_high():
    videos = [{"views": 0}, {"views": 0}, {"views": 0}, {"views": 1000}]
    assert view_gini(videos) == 0.75


def test_empty_catalogue():
    assert view_gini([]) == 0.0


def test_negative_views_rejected():
    with pytest.raises(ValueError):
        view_gini([{"views": -1}, {"views": 10}])


def test_missing_views_key():
    with pytest.raises(KeyError):
        view_gini([{"title": "a"}])
