import pandas as pd
import pytest

from ytagent.frame import first_date_reaching


def _frame():
    return pd.DataFrame({
        "date": ["2026-11-04", "2026-11-02", "2026-11-03", "2026-11-05"],
        "subscribers": [1_005, 950, 990, 1_020],
        "watch_hours": [3_900.0, 3_700.0, 3_800.0, 4_050.0],
    })


def test_subscriber_milestone_date_from_unsorted_export():
    assert first_date_reaching(_frame(), 1_000) == pd.Timestamp("2026-11-04")


def test_watch_hours_column_and_exact_match():
    assert first_date_reaching(_frame(), 4_000, "watch_hours") == pd.Timestamp("2026-11-05")
    assert first_date_reaching(_frame(), 990) == pd.Timestamp("2026-11-03")


def test_never_reached():
    assert first_date_reaching(_frame(), 10_000) is None


def test_invalid_column_or_frame():
    with pytest.raises(ValueError):
        first_date_reaching(_frame(), 10, "new_subscribers")
    with pytest.raises(ValueError):
        first_date_reaching(pd.DataFrame({"date": ["2026-11-02"]}), 10)
