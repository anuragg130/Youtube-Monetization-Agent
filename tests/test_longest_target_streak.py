import pandas as pd
import pytest

from ytagent.frame import longest_target_streak

# daily subscriber gains after sorting by date: 10, 20, 5, 15, 12
DF = pd.DataFrame(
    {
        "date": ["2026-02-01", "2026-02-02", "2026-02-03", "2026-02-04", "2026-02-05", "2026-02-06"],
        "subscribers": [100, 110, 130, 135, 150, 162],
        "watch_hours": [5.0, 6.0, 8.0, 8.5, 10.0, 11.0],
    }
)


def test_counts_longest_consecutive_run():
    assert longest_target_streak(DF, 10) == 2
    assert longest_target_streak(DF, 5) == 5


def test_unsorted_input_is_handled():
    assert longest_target_streak(DF.iloc[::-1], 12) == 2


def test_no_hits_gives_zero():
    assert longest_target_streak(DF, 100) == 0


def test_watch_hour_column():
    assert longest_target_streak(DF, 1.0, column="new_watch_hours") == 2


@pytest.mark.parametrize("target,column", [(-1, "new_subscribers"), (1, "views")])
def test_rejects_invalid_arguments(target, column):
    with pytest.raises(ValueError):
        longest_target_streak(DF, target, column=column)
