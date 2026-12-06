import pandas as pd
import pytest

from ytagent.frame import best_month


def _frame():
    return pd.DataFrame(
        {
            "date": ["2026-10-30", "2026-10-31", "2026-11-01", "2026-11-02", "2026-12-01"],
            "subscribers": [100, 120, 160, 170, 175],
            "watch_hours": [10.0, 12.0, 13.0, 20.0, 21.0],
        }
    )


def test_best_month_by_subscribers():
    assert best_month(_frame()) == {"month": "2026-11", "gain": 50}


def test_best_month_by_watch_hours():
    result = best_month(_frame(), column="new_watch_hours")
    assert result["month"] == "2026-11"
    assert result["gain"] == pytest.approx(8.0)


def test_best_month_rejects_bad_input():
    with pytest.raises(ValueError):
        best_month(_frame(), column="views")
    with pytest.raises(ValueError):
        best_month(_frame().iloc[0:0])
