"""YouTube Partner Program eligibility checks."""
from typing import List

SUBSCRIBER_THRESHOLD = 1000
WATCH_HOURS_THRESHOLD = 4000


def is_eligible(subscribers: int, watch_hours_12m: float) -> bool:
    """Return True if a channel meets the standard YPP thresholds.

    Raises:
        ValueError: if either metric is negative.
    """
    if subscribers < 0 or watch_hours_12m < 0:
        raise ValueError("subscribers and watch hours must be non-negative")
    return subscribers >= SUBSCRIBER_THRESHOLD and watch_hours_12m >= WATCH_HOURS_THRESHOLD


def missing_requirements(subscribers: int, watch_hours_12m: float) -> List[str]:
    """Return a human-readable line for each unmet YPP threshold.

    An empty list means the channel is eligible, e.g. ``(800, 4500)`` gives
    ``["200 more subscribers"]``.

    Raises:
        ValueError: if either metric is negative.
    """
    if subscribers < 0 or watch_hours_12m < 0:
        raise ValueError("subscribers and watch hours must be non-negative")
    missing = []
    if subscribers < SUBSCRIBER_THRESHOLD:
        missing.append(f"{SUBSCRIBER_THRESHOLD - subscribers:,} more subscribers")
    if watch_hours_12m < WATCH_HOURS_THRESHOLD:
        missing.append(f"{WATCH_HOURS_THRESHOLD - watch_hours_12m:,.1f} more watch hours")
    return missing


def watch_hours_surplus(watch_hours_12m: float) -> float:
    """Return how many 12-month watch hours sit above the 4,000-hour threshold.

    The long-form counterpart of :func:`ytagent.shorts.shorts_views_surplus`:
    watch hours are counted over a rolling 12 months, so this is the cushion
    that can age out before the channel drops below the requirement. Returns
    0.0 when below the threshold; the result is rounded to one decimal.

    Raises:
        ValueError: if ``watch_hours_12m`` is negative.
    """
    if watch_hours_12m < 0:
        raise ValueError("watch hours must be non-negative")
    return round(max(0.0, watch_hours_12m - WATCH_HOURS_THRESHOLD), 1)


def subscriber_surplus(subscribers: int) -> int:
    """Return how many subscribers sit above the 1,000-subscriber threshold.

    Companion to :func:`watch_hours_surplus`: unsubscribes can push a
    channel back under the requirement, so this is the cushion it can lose
    before YPP eligibility is at risk. Returns 0 when below the threshold.

    Raises:
        ValueError: if ``subscribers`` is negative.
    """
    if subscribers < 0:
        raise ValueError("subscribers must be non-negative")
    return max(0, subscribers - SUBSCRIBER_THRESHOLD)
