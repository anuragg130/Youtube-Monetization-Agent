import pytest

from ytagent.growth import current_drawdown_percent, max_drawdown_percent


def test_below_previous_high():
    assert current_drawdown_percent([800, 1000, 950, 900]) == 10.0


def test_at_peak_is_zero():
    assert current_drawdown_percent([100, 120, 110, 130]) == 0.0
    assert current_drawdown_percent([500]) == 0.0


def test_recovered_series_differs_from_max_drawdown():
    counts = [800, 1000, 900, 1100]
    assert max_drawdown_percent(counts) == 10.0
    assert current_drawdown_percent(counts) == 0.0


@pytest.mark.parametrize("counts", [[], [100, 0], [100, -5]])
def test_rejects_invalid_input(counts):
    with pytest.raises(ValueError):
        current_drawdown_percent(counts)
