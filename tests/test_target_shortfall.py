import pandas as pd
import pytest

from ytagent.frame import target_shortfall

DF = pd.DataFrame(
    {
        "date": ["2026-01-03", "2026-01-01", "2026-01-02", "2026-01-04"],
        "subscribers": [130, 100, 110, 155],
        "watch_hours": [16.0, 10.0, 12.5, 21.0],
    }
)


def test_sums_only_missed_amounts():
    # gains in date order are 10, 20, 25
    assert target_shortfall(DF, 20) == 10.0
    assert target_shortfall(DF, 30) == 35.0


def test_zero_when_target_always_met():
    assert target_shortfall(DF, 5) == 0.0


def test_watch_hours_column():
    # watch-hour gains are 2.5, 3.5, 5.0
    assert target_shortfall(DF, 4.0, column="new_watch_hours") == pytest.approx(2.0)


def test_rejects_bad_arguments():
    with pytest.raises(ValueError):
        target_shortfall(DF, -1)
    with pytest.raises(ValueError):
        target_shortfall(DF, 10, column="views")
