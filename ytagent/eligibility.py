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
