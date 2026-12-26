import pandas as pd
import pytest

from ytagent.frame import gain_share_by_weekday


def _frame(subscribers):
    # 2026-11-02 is a Monday.
    return pd.DataFrame({
        "date": ["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-10"],
        "subscribers": subscribers,
        "watch_hours": [10.0, 12.0, 13.0, 20.5, 22.0],
    })


def test_shares_of_total_subscriber_gain():
    # Gains: Tue 10, Wed 30, Thu 10, Tue 30 -> Tue 40/80, Wed 30/80, Thu 10/80.
    shares = gain_share_by_weekday(_frame([100, 110, 140, 150, 180]))
    assert list(shares.index) == ["Tuesday", "Wednesday", "Thursday"]
    assert shares.tolist() == [50.0, 37.5, 12.5]


def test_zero_total_gain_gives_zero_shares():
    shares = gain_share_by_weekday(_frame([100] * 5))
    assert shares.tolist() == [0.0, 0.0, 0.0]


def test_rejects_unknown_column():
    with pytest.raises(ValueError):
        gain_share_by_weekday(_frame([100, 110, 140, 150, 180]), "views")
