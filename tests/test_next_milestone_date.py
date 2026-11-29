import datetime

from ytagent.milestones import next_milestone_date


def test_date_from_steady_growth():
    start = datetime.date(2026, 1, 1)
    assert next_milestone_date(750, 20, today=start) == datetime.date(2026, 1, 14)


def test_crosses_month_boundary():
    start = datetime.date(2026, 2, 25)
    assert next_milestone_date(9_900, 25, today=start) == datetime.date(2026, 3, 1)


def test_no_growth_returns_none():
    assert next_milestone_date(750, 0, today=datetime.date(2026, 1, 1)) is None


def test_past_final_milestone_returns_none():
    assert next_milestone_date(20_000_000, 100) is None


def test_defaults_to_today():
    expected = datetime.date.today() + datetime.timedelta(days=1)
    assert next_milestone_date(999, 5) == expected
