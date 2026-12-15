import pandas as pd
import pytest

from ytagent.frame import best_gain_weekday


def _frame():
    # 2026-11-02 is a Monday.
    return pd.DataFrame({
        "date": ["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-10"],
        "subscribers": [100, 110, 140, 150, 180],
        "watch_hours": [10.0, 12.0, 13.0, 20.5, 22.0],
    })


def test_best_gain_weekday_for_subscribers():
    # Tuesday gains are 10 and 30 (mean 20); Wednesday gains 30.
    assert best_gain_weekday(_frame()) == {"weekday": "Wednesday", "average_gain": 30.0}


def test_best_gain_weekday_for_watch_hours():
    assert best_gain_weekday(_frame(), "new_watch_hours") == {
        "weekday": "Thursday",
        "average_gain": 7.5,
    }


def test_best_gain_weekday_validation():
    with pytest.raises(ValueError):
        best_gain_weekday(_frame(), "views")
    with pytest.raises(ValueError):
        best_gain_weekday(_frame().head(1))
