import pytest

from ytagent.engagement import channel_conversion_rate


def test_weights_by_views():
    videos = [
        {"title": "viral", "new_subscribers": 90, "views": 9000},
        {"title": "niche", "new_subscribers": 10, "views": 1000},
        {"title": "flop", "new_subscribers": 0, "views": 0},
    ]
    assert channel_conversion_rate(videos) == 10.0


def test_no_views_gives_zero():
    assert channel_conversion_rate([]) == 0.0
    assert channel_conversion_rate([{"new_subscribers": 0, "views": 0}]) == 0.0


def test_rejects_negative_counts():
    with pytest.raises(ValueError):
        channel_conversion_rate([{"new_subscribers": -1, "views": 10}])


def test_missing_key():
    with pytest.raises(KeyError):
        channel_conversion_rate([{"views": 10}])
