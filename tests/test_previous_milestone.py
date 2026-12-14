import pytest

from ytagent.milestones import MILESTONES, previous_milestone


@pytest.mark.parametrize(
    "subscribers, expected",
    [(0, None), (99, None), (100, 100), (750, 500), (1_000, 1_000), (250_000, 100_000)],
)
def test_previous_milestone(subscribers, expected):
    assert previous_milestone(subscribers) == expected


def test_past_final_milestone():
    assert previous_milestone(MILESTONES[-1] * 2) == MILESTONES[-1]


def test_rejects_negative_subscribers():
    with pytest.raises(ValueError):
        previous_milestone(-5)
