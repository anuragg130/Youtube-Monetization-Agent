import pandas as pd
import pytest

from ytagent.frame import target_hit_rate_by_weekday

# 2026-01-01 is a Thursday; gains run Fri 10, Sat 20, Sun 25, ..., Fri 5, Sat 30.
DF = pd.DataFrame(
    {
        "date": pd.date_range("2026-01-01", periods=10).astype(str),
        "subscribers": [100, 110, 130, 155, 160, 170, 175, 190, 195, 225],
        "watch_hours": [10.0] * 10,
    }
)


def test_rates_per_weekday_in_calendar_order():
    rates = target_hit_rate_by_weekday(DF, 15)
    assert list(rates.index) == [
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
    ]
    assert rates["Friday"] == 0.0
    assert rates["Saturday"] == 100.0
    assert rates["Sunday"] == 100.0
    assert rates["Thursday"] == 100.0


def test_partial_weekday_share():
    rates = target_hit_rate_by_weekday(DF, 8)
    assert rates["Friday"] == 50.0


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        target_hit_rate_by_weekday(DF, -1)
    with pytest.raises(ValueError):
        target_hit_rate_by_weekday(DF, 5, column="views")
    with pytest.raises(ValueError):
        target_hit_rate_by_weekday(DF.head(1), 5)
