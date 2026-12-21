import pytest

from ytagent.progress import limiting_requirement


@pytest.mark.parametrize(
    "metrics, expected",
    [
        ((500, 3000, 10, 100), "subscribers"),  # 50 days vs 10
        ((900, 2000, 10, 50), "watch_hours"),  # 10 days vs 40
        ((500, 3000, 10, 20), "both"),  # 50 days each
        ((1500, 3000, 0, 20), "watch_hours"),  # subscribers already met
        ((1500, 4200, 0, 0), None),
    ],
)
def test_picks_slowest_threshold(metrics, expected):
    assert limiting_requirement(*metrics) == expected


def test_stalled_gap_outranks_a_closing_one():
    assert limiting_requirement(999, 0, 0, 1) == "subscribers"
    assert limiting_requirement(500, 3000, 0, 0) == "both"


def test_rejects_negative_values():
    with pytest.raises(ValueError):
        limiting_requirement(500, 3000, -1, 10)
    with pytest.raises(ValueError):
        limiting_requirement(-1, 3000, 1, 10)
