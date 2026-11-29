import pytest

from ytagent.engagement import conversion_rates_by_video


def test_rates_per_video():
    videos = [
        {"title": "Intro", "new_subscribers": 12, "views": 4000},
        {"title": "Deep dive", "new_subscribers": 30, "views": 3000},
        {"title": "Draft", "new_subscribers": 0, "views": 0},
    ]
    assert conversion_rates_by_video(videos) == {"Intro": 3.0, "Deep dive": 10.0, "Draft": 0.0}


def test_empty_input():
    assert conversion_rates_by_video([]) == {}


def test_duplicate_titles_rejected():
    video = {"title": "A", "new_subscribers": 1, "views": 10}
    with pytest.raises(ValueError):
        conversion_rates_by_video([video, video])


def test_missing_key_raises():
    with pytest.raises(KeyError):
        conversion_rates_by_video([{"title": "A", "views": 10}])
