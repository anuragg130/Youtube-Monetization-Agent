import pytest

from ytagent.revenue import revenue_gini


def test_even_revenue_is_zero():
    assert revenue_gini([5.0, 5.0, 5.0]) == 0.0


def test_single_earner_approaches_one():
    assert revenue_gini([0.0, 0.0, 0.0, 10.0]) == 0.75


def test_partial_concentration():
    assert revenue_gini([1.0, 2.0, 3.0]) == 0.222


def test_empty_and_zero_series():
    assert revenue_gini([]) == 0.0
    assert revenue_gini([0.0, 0.0]) == 0.0


def test_rejects_negative_amounts():
    with pytest.raises(ValueError):
        revenue_gini([1.0, -1.0])
