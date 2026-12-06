from datetime import date

import pytest

from ytagent.progress import days_to_eligibility, eligibility_date


def test_adds_estimated_days_to_start():
    start = date(2026, 1, 1)
    days = days_to_eligibility(710, 2500, 22.5, 40)
    assert eligibility_date(710, 2500, 22.5, 40, start=start) == date(2026, 2, 8)
    assert (eligibility_date(710, 2500, 22.5, 40, start=start) - start).days == days


def test_already_eligible_returns_start():
    assert eligibility_date(1500, 4200, 0, 0, start=date(2026, 6, 1)) == date(2026, 6, 1)


def test_defaults_to_today_and_handles_stalled_growth():
    assert eligibility_date(1500, 4200, 0, 0) == date.today()
    assert eligibility_date(500, 100, 5, 0) is None


def test_rejects_negative_rates():
    with pytest.raises(ValueError):
        eligibility_date(500, 100, -1, 5)
