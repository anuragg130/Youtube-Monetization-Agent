import pytest

from ytagent.milestones import MILESTONES, milestones_remaining, next_milestone


def test_lists_gaps_to_each_remaining_milestone():
    remaining = milestones_remaining(750)
    assert remaining[:2] == [(1000, 250), (10_000, 9250)]
    assert remaining[-1] == (MILESTONES[-1], MILESTONES[-1] - 750)


def test_first_entry_matches_next_milestone():
    for subscribers in (0, 99, 100, 5_000, 999_999):
        assert milestones_remaining(subscribers)[0][0] == next_milestone(subscribers)


def test_reached_milestone_is_not_remaining():
    assert milestones_remaining(1000)[0] == (10_000, 9000)


def test_empty_after_last_milestone_and_negative_rejected():
    assert milestones_remaining(MILESTONES[-1]) == []
    with pytest.raises(ValueError):
        milestones_remaining(-1)
