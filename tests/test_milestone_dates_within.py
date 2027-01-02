import datetime

import pytest

from ytagent.milestones import milestone_dates_within, next_milestone_date

START = datetime.date(2026, 1, 1)


def test_dates_for_every_reachable_milestone():
    assert milestone_dates_within(900, 50, 365, today=START) == [
        (1000, datetime.date(2026, 1, 3)),
        (10000, datetime.date(2026, 7, 2)),
    ]


def test_first_entry_matches_next_milestone_date():
    first = milestone_dates_within(750, 20, 30, today=START)[0]
    assert first == (1000, next_milestone_date(750, 20, today=START))


def test_short_horizon_or_no_growth_is_empty():
    assert milestone_dates_within(900, 50, 1, today=START) == []
    assert milestone_dates_within(900, 0, 365, today=START) == []


def test_defaults_to_today():
    result = milestone_dates_within(99, 1, 5)
    assert result == [(100, datetime.date.today() + datetime.timedelta(days=1))]


def test_invalid_input():
    with pytest.raises(ValueError):
        milestone_dates_within(-1, 10, 5, today=START)
    with pytest.raises(ValueError):
        milestone_dates_within(10, 10, -5, today=START)
