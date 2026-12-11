import pytest

from ytagent.growth import current_drawdown_percent, recovery_gain_percent


def test_gain_needed_to_regain_peak():
    assert recovery_gain_percent([800, 1000, 950, 900]) == 11.11


def test_zero_when_at_peak():
    assert recovery_gain_percent([500, 700, 900]) == 0.0


def test_recovery_exceeds_drawdown():
    counts = [1000, 500]
    assert current_drawdown_percent(counts) == 50.0
    assert recovery_gain_percent(counts) == 100.0


@pytest.mark.parametrize("counts", [[], [100, 0], [-5, 10]])
def test_rejects_invalid_series(counts):
    with pytest.raises(ValueError):
        recovery_gain_percent(counts)
