import pandas as pd
import pytest

from ytagent.frame import days_meeting_target, days_missing_target, target_shortfall

DF = pd.DataFrame(
    {
        "date": ["2026-01-03", "2026-01-01", "2026-01-02", "2026-01-04"],
        "subscribers": [130, 100, 110, 155],
        "watch_hours": [16.0, 10.0, 12.5, 21.0],
    }
)


def test_returns_days_below_target_with_shortfall():
    misses = days_missing_target(DF, 20)
    assert misses["date"].dt.strftime("%Y-%m-%d").tolist() == ["2026-01-02"]
    assert misses["new_subscribers"].tolist() == [10]
    assert misses["shortfall"].tolist() == [10]


def test_complements_meeting_target_and_matches_total_shortfall():
    misses = days_missing_target(DF, 22)
    hits = days_meeting_target(DF, 22)
    assert len(misses) + len(hits) == len(DF) - 1
    assert misses["shortfall"].sum() == target_shortfall(DF, 22)


def test_watch_hours_column_and_bad_input():
    assert len(days_missing_target(DF, 4.0, column="new_watch_hours")) == 2
    with pytest.raises(ValueError):
        days_missing_target(DF, -1)
    with pytest.raises(ValueError):
        days_missing_target(DF, 1, column="views")
