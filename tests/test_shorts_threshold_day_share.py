import pytest

from ytagent.shorts import shorts_threshold_day_share


def test_share_of_qualifying_days():
    assert shorts_threshold_day_share([60, 50, 0, 0], threshold=100) == 75.0


def test_never_reaching_bar_is_zero():
    assert shorts_threshold_day_share([10, 20, 30], threshold=100) == 0.0
    assert shorts_threshold_day_share([]) == 0.0


def test_rounds_to_two_decimals():
    assert shorts_threshold_day_share([100, 0, 0], threshold=200) == 0.0
    assert shorts_threshold_day_share([0, 0, 100], threshold=100) == 33.33


def test_invalid_input_raises():
    with pytest.raises(ValueError):
        shorts_threshold_day_share([10], threshold=0)
    with pytest.raises(ValueError):
        shorts_threshold_day_share([], threshold=-5)
    with pytest.raises(ValueError):
        shorts_threshold_day_share([10, -1], threshold=5)
