import pytest

from ytagent.growth import days_meeting_gain


def test_days_meeting_gain_counts_inclusive_threshold():
    assert days_meeting_gain([100, 112, 118, 140, 150], 10) == 3


def test_days_meeting_gain_handles_losses_and_negative_threshold():
    assert days_meeting_gain([50, 45, 45, 60], 0) == 2
    assert days_meeting_gain([50, 45, 45, 60], -10) == 3


def test_days_meeting_gain_needs_two_values():
    with pytest.raises(ValueError):
        days_meeting_gain([10], 1)
