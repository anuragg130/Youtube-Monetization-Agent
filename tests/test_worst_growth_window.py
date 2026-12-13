import pytest

from ytagent.growth import worst_growth_window


def test_finds_slowest_stretch():
    counts = [100, 150, 200, 205, 208, 260, 320]
    assert worst_growth_window(counts, window=2) == (2, 8)


def test_reports_losses_as_negative_gain():
    assert worst_growth_window([500, 520, 490, 470, 480], window=2) == (1, -50)


def test_ties_keep_earliest():
    assert worst_growth_window([0, 10, 20, 30], window=1) == (0, 10)


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        worst_growth_window([1, 2, 3], window=0)
    with pytest.raises(ValueError):
        worst_growth_window([1, 2], window=2)
