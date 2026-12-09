import math

import pytest

from ytagent.revenue import revenue_target_pace


def test_behind_target():
    status = revenue_target_pace(320, 21, 500)
    assert status["projected"] == 457.14
    assert status["gap"] == -42.86
    assert status["daily_pace"] == 15.24
    assert status["required_daily"] == 20.0
    assert status["on_track"] is False


def test_ahead_of_target():
    status = revenue_target_pace(300, 15, 400)
    assert status["projected"] == 600.0
    assert status["gap"] == 200.0
    assert status["on_track"] is True


def test_target_already_met_needs_nothing_more():
    assert revenue_target_pace(550, 20, 500)["required_daily"] == 0.0


def test_last_day_of_period():
    assert revenue_target_pace(500, 30, 500)["required_daily"] == 0.0
    assert math.isinf(revenue_target_pace(400, 30, 500)["required_daily"])


@pytest.mark.parametrize("earned, elapsed, target", [(10, 5, -1), (-1, 5, 100), (10, 0, 100)])
def test_rejects_invalid_input(earned, elapsed, target):
    with pytest.raises(ValueError):
        revenue_target_pace(earned, elapsed, target)
