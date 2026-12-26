import pytest

from ytagent.milestones import days_to_next_milestone, subs_per_day_for_next_milestone


def test_pace_to_next_milestone():
    assert subs_per_day_for_next_milestone(750, 10) == 25.0
    assert subs_per_day_for_next_milestone(1_000, 30) == 300.0
    assert subs_per_day_for_next_milestone(0, 3) == 33.33


def test_pace_round_trips_with_days_to_next_milestone():
    pace = subs_per_day_for_next_milestone(4_200, 45)
    assert days_to_next_milestone(4_200, pace) <= 45


def test_pace_none_when_all_milestones_passed():
    assert subs_per_day_for_next_milestone(10_000_000, 5) is None


@pytest.mark.parametrize("subscribers, days", [(-1, 10), (500, 0)])
def test_pace_rejects_bad_input(subscribers, days):
    with pytest.raises(ValueError):
        subs_per_day_for_next_milestone(subscribers, days)
