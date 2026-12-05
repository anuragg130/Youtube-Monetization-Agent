import pytest

from ytagent.milestones import MILESTONES, subscribers_to_next_milestone


def test_gap_to_next_milestone():
    assert subscribers_to_next_milestone(750) == 250
    assert subscribers_to_next_milestone(0) == 100


def test_reached_milestone_moves_on():
    assert subscribers_to_next_milestone(1_000) == 9_000


def test_past_final_milestone():
    assert subscribers_to_next_milestone(MILESTONES[-1]) is None


def test_negative_rejected():
    with pytest.raises(ValueError):
        subscribers_to_next_milestone(-5)
