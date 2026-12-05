import pytest

from ytagent.revenue import earning_streaks, longest_earning_streak


def test_lists_each_run_in_order():
    assert earning_streaks([3.0, 0.0, 2.0, 4.5, 0.0, 1.0]) == [1, 2, 1]


def test_longest_run_matches_longest_earning_streak():
    revenues = [1.0, 2.0, 0.0, 5.0, 5.0, 5.0, 0.0]
    assert max(earning_streaks(revenues)) == longest_earning_streak(revenues)


def test_threshold_filters_small_days():
    assert earning_streaks([12.0, 4.0, 15.0, 11.0], threshold=10) == [1, 2]


def test_no_earning_days():
    assert earning_streaks([]) == []
    assert earning_streaks([0.0, 0.0]) == []


def test_rejects_negative_values():
    with pytest.raises(ValueError):
        earning_streaks([1.0, -1.0])
    with pytest.raises(ValueError):
        earning_streaks([1.0], threshold=-1)
