import pytest

from ytagent.growth import daily_gain_percentile


def test_nearest_rank_percentiles():
    counts = [0, 10, 30, 35, 85]
    assert daily_gain_percentile(counts, 75) == 20
    assert daily_gain_percentile(counts, 100) == 50
    assert daily_gain_percentile(counts, 0) == 5


def test_handles_negative_gains():
    assert daily_gain_percentile([100, 90, 95], 50) == -10


@pytest.mark.parametrize("counts, pct", [([1, 2], -1), ([1, 2], 101), ([1], 50)])
def test_rejects_bad_input(counts, pct):
    with pytest.raises(ValueError):
        daily_gain_percentile(counts, pct)
