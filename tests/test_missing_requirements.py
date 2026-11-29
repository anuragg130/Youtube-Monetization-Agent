import pytest

from ytagent.eligibility import is_eligible, missing_requirements


def test_eligible_channel_has_nothing_missing():
    assert missing_requirements(1000, 4000) == []
    assert is_eligible(1000, 4000)


def test_lists_each_unmet_threshold():
    assert missing_requirements(800, 4500) == ["200 more subscribers"]
    assert missing_requirements(0, 1500.5) == [
        "1,000 more subscribers",
        "2,499.5 more watch hours",
    ]


def test_rejects_negative_metrics():
    with pytest.raises(ValueError):
        missing_requirements(-1, 0)
