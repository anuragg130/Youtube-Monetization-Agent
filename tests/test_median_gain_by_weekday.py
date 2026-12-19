import pandas as pd
import pytest

from ytagent.frame import average_gain_by_weekday, median_gain_by_weekday


def _frame():
    # 2026-11-02 is a Monday; 2026-11-17 is a viral Tuesday.
    return pd.DataFrame({
        "date": ["2026-11-02", "2026-11-03", "2026-11-09", "2026-11-10", "2026-11-17"],
        "subscribers": [100, 110, 120, 140, 440],
        "watch_hours": [10.0, 11.0, 13.0, 14.0, 20.0],
    })


def test_median_resists_a_viral_day():
    medians = median_gain_by_weekday(_frame())
    assert list(medians.index) == ["Monday", "Tuesday"]
    # Tuesday gains are 10, 20 and 300.
    assert medians["Tuesday"] == 20
    assert average_gain_by_weekday(_frame())["Tuesday"] == pytest.approx(110)


def test_watch_hours_column():
    medians = median_gain_by_weekday(_frame(), "new_watch_hours")
    assert medians["Monday"] == pytest.approx(2.0)
    assert medians["Tuesday"] == pytest.approx(1.0)


def test_invalid_column_raises():
    with pytest.raises(ValueError):
        median_gain_by_weekday(_frame(), "subscribers")


def test_single_row_raises():
    with pytest.raises(ValueError):
        median_gain_by_weekday(_frame().iloc[:1])
