import pytest

from ytagent.milestones import (
    MILESTONES,
    subscribers_since_milestone,
    subscribers_to_next_milestone,
)


@pytest.mark.parametrize(
    "subscribers, expected",
    [(0, 0), (60, 60), (100, 0), (750, 250), (1_000, 0), (12_345, 2_345)],
)
def test_subscribers_since_milestone(subscribers, expected):
    assert subscribers_since_milestone(subscribers) == expected


def test_gap_sides_sum_to_milestone_span():
    since = subscribers_since_milestone(750)
    remaining = subscribers_to_next_milestone(750)
    assert since + remaining == 1_000 - 500


def test_past_final_milestone():
    assert subscribers_since_milestone(MILESTONES[-1] + 42) == 42


def test_rejects_negative_subscribers():
    with pytest.raises(ValueError):
        subscribers_since_milestone(-1)
