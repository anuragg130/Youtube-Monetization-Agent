import pytest

from ytagent.growth import best_growth_window


def test_finds_window_across_week_boundary():
    counts = [100, 101, 102, 103, 104, 105, 106, 150, 200, 201]
    assert best_growth_window(counts, window=2) == (6, 94)


def test_ties_keep_earliest():
    assert best_growth_window([0, 10, 20, 30], window=1) == (0, 10)


def test_whole_series_window():
    assert best_growth_window([5, 7, 12], window=2) == (0, 7)


def test_rejects_bad_input():
    with pytest.raises(ValueError):
        best_growth_window([1, 2, 3], window=0)
    with pytest.raises(ValueError):
        best_growth_window([1, 2, 3], window=3)
