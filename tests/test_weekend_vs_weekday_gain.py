import pandas as pd
import pytest

from ytagent.frame import weekend_vs_weekday_gain


def _frame(subscribers):
    # 2026-11-27 is a Friday, so the gains fall on Sat, Sun, Mon, Tue.
    dates = pd.date_range("2026-11-27", periods=len(subscribers)).strftime("%Y-%m-%d")
    return pd.DataFrame({
        "date": list(dates),
        "subscribers": subscribers,
        "watch_hours": [float(i) for i in range(len(subscribers))],
    })


def test_weekend_lift():
    result = weekend_vs_weekday_gain(_frame([100, 130, 160, 180, 200]))
    assert result == {"weekday": 20.0, "weekend": 30.0, "weekend_lift_percent": 50.0}


def test_no_weekend_days():
    df = _frame([100, 110, 120])
    df["date"] = ["2026-11-30", "2026-12-01", "2026-12-02"]
    assert weekend_vs_weekday_gain(df)["weekend"] == 0.0


def test_rejects_unknown_column():
    with pytest.raises(ValueError):
        weekend_vs_weekday_gain(_frame([1, 2, 3]), column="views")


def test_requires_two_rows():
    with pytest.raises(ValueError):
        weekend_vs_weekday_gain(_frame([1]))
