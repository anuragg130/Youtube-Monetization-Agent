import pytest

from ytagent.milestones import days_to_next_milestone, milestones_within


def test_lists_milestones_inside_horizon():
    assert milestones_within(900, 50, 30) == [(1_000, 2)]
    assert milestones_within(400, 100, 100) == [(500, 1), (1_000, 6), (10_000, 96)]


def test_first_day_matches_days_to_next_milestone():
    first = milestones_within(750, 20, 365)[0]
    assert first == (1_000, days_to_next_milestone(750, 20))


def test_no_growth_or_short_horizon():
    assert milestones_within(900, 0, 30) == []
    assert milestones_within(900, 10, 5) == []
    assert milestones_within(20_000_000, 1000, 365) == []


def test_rejects_negative_input():
    with pytest.raises(ValueError):
        milestones_within(-1, 10, 5)
    with pytest.raises(ValueError):
        milestones_within(10, 10, -5)
