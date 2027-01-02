import pytest

from ytagent.shorts import first_shorts_threshold_day, shorts_threshold_regain_days


def test_first_crossing_is_reported():
    assert shorts_threshold_regain_days([40, 70, 0], threshold=100) == [1]
    assert first_shorts_threshold_day([40, 70, 0], threshold=100) == 1


def test_regain_after_loss():
    views = [100] + [0] * 89 + [0, 100] + [0] * 5
    # day 0 starts above the bar, lost on day 90, regained on day 91
    assert shorts_threshold_regain_days(views, threshold=100) == [91]


def test_never_reached_or_empty():
    assert shorts_threshold_regain_days([1, 2, 3], threshold=100) == []
    assert shorts_threshold_regain_days([]) == []


def test_invalid_input():
    with pytest.raises(ValueError):
        shorts_threshold_regain_days([1], threshold=0)
    with pytest.raises(ValueError):
        shorts_threshold_regain_days([-3, 4])
