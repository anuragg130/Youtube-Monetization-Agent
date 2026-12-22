import pytest

from ytagent.shorts import limiting_shorts_requirement


@pytest.mark.parametrize(
    "metrics, expected",
    [
        ((500, 9_000_000, 10, 100_000), "subscribers"),  # 50 days vs 10
        ((900, 6_000_000, 10, 100_000), "shorts_views"),  # 10 days vs 40
        ((500, 5_000_000, 10, 100_000), "both"),  # 50 days each
        ((1_200, 2_000_000, 0, 50_000), "shorts_views"),  # subscribers already met
        ((1_200, 12_000_000, 0, 0), None),
    ],
)
def test_picks_slowest_threshold(metrics, expected):
    assert limiting_shorts_requirement(*metrics) == expected


def test_stalled_gap_outranks_a_closing_one():
    assert limiting_shorts_requirement(999, 0, 0, 1_000_000) == "subscribers"
    assert limiting_shorts_requirement(500, 1_000, 0, 0) == "both"


def test_rejects_negative_values():
    with pytest.raises(ValueError):
        limiting_shorts_requirement(500, 1_000, -1, 10)
    with pytest.raises(ValueError):
        limiting_shorts_requirement(500, -1, 1, 10)
