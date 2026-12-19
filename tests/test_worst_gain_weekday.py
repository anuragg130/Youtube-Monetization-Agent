import pandas as pd
import pytest

from ytagent.frame import worst_gain_weekday


def _frame():
    # 2026-11-02 is a Monday.
    return pd.DataFrame({
        "date": ["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-10"],
        "subscribers": [100, 110, 140, 150, 180],
        "watch_hours": [10.0, 12.0, 13.0, 20.5, 22.0],
    })


def test_worst_gain_weekday_for_subscribers():
    # Tuesday mean 20, Wednesday 30, Thursday 10.
    assert worst_gain_weekday(_frame()) == {"weekday": "Thursday", "average_gain": 10.0}


def test_worst_gain_weekday_for_watch_hours():
    # Tuesday mean 1.75, Wednesday 1.0, Thursday 7.5.
    assert worst_gain_weekday(_frame(), "new_watch_hours") == {
        "weekday": "Wednesday",
        "average_gain": 1.0,
    }


def test_worst_gain_weekday_validation():
    with pytest.raises(ValueError):
        worst_gain_weekday(_frame(), "views")
    with pytest.raises(ValueError):
        worst_gain_weekday(_frame().head(1))
