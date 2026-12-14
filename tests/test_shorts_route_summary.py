import pytest

from ytagent.shorts import shorts_route_summary


def test_summary_for_channel_still_short():
    summary = shorts_route_summary(400, 5_000_000)
    assert summary["eligible"] is False
    assert summary["subscribers_needed"] == 600
    assert summary["shorts_views_needed"] == 5_000_000
    assert summary["progress"] == {"subscribers": 40.0, "shorts_views": 50.0}
    assert summary["pace_ratio"] == 0.5
    assert summary["views_surplus"] == 0


def test_summary_for_eligible_channel():
    summary = shorts_route_summary(1_500, 12_000_000)
    assert summary["eligible"] is True
    assert summary["subscribers_needed"] == 0
    assert summary["shorts_views_needed"] == 0
    assert summary["views_surplus"] == 2_000_000


def test_summary_rejects_negative_metrics():
    with pytest.raises(ValueError):
        shorts_route_summary(-1, 0)
