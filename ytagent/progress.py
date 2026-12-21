"""Track how far a channel is from YouTube Partner Program thresholds."""
import math
from datetime import date, timedelta
from typing import Dict, Optional

from ytagent.eligibility import SUBSCRIBER_THRESHOLD, WATCH_HOURS_THRESHOLD


def _check_metrics(subscribers: int, watch_hours_12m: float) -> None:
    if subscribers < 0 or watch_hours_12m < 0:
        raise ValueError("subscribers and watch hours must be non-negative")


def eligibility_gap(subscribers: int, watch_hours_12m: float) -> Dict[str, float]:
    """Return the subscribers and watch hours still needed (0 when met).

    Raises:
        ValueError: if either metric is negative.
    """
    _check_metrics(subscribers, watch_hours_12m)
    return {
        "subscribers_needed": max(0, SUBSCRIBER_THRESHOLD - subscribers),
        "watch_hours_needed": max(0.0, WATCH_HOURS_THRESHOLD - watch_hours_12m),
    }


def progress_percent(subscribers: int, watch_hours_12m: float) -> Dict[str, float]:
    """Return percentage progress toward each threshold, capped at 100.

    Raises:
        ValueError: if either metric is negative.
    """
    _check_metrics(subscribers, watch_hours_12m)
    return {
        "subscribers": round(min(100.0, subscribers / SUBSCRIBER_THRESHOLD * 100), 1),
        "watch_hours": round(min(100.0, watch_hours_12m / WATCH_HOURS_THRESHOLD * 100), 1),
    }


def days_to_eligibility(
    subscribers: int,
    watch_hours_12m: float,
    subs_per_day: float,
    watch_hours_per_day: float,
) -> Optional[int]:
    """Estimate whole days until both YPP thresholds are met at steady growth.

    Returns 0 if the channel already qualifies, or ``None`` if a remaining gap
    can never close because its daily growth rate is zero.

    Raises:
        ValueError: if either growth rate is negative.
    """
    if subs_per_day < 0 or watch_hours_per_day < 0:
        raise ValueError("daily growth rates must be non-negative")
    gap = eligibility_gap(subscribers, watch_hours_12m)
    days = 0
    for needed, rate in (
        (gap["subscribers_needed"], subs_per_day),
        (gap["watch_hours_needed"], watch_hours_per_day),
    ):
        if needed <= 0:
            continue
        if rate == 0:
            return None
        days = max(days, math.ceil(needed / rate))
    return days


def required_daily_growth(subscribers: int, watch_hours_12m: float, days: int) -> Dict[str, float]:
    """Return the daily growth needed to meet both YPP thresholds within ``days``.

    The inverse of :func:`days_to_eligibility`. Rates are 0 for thresholds
    that are already met.

    Raises:
        ValueError: if ``days`` is not a positive integer.
    """
    if days < 1:
        raise ValueError("days must be at least 1")
    gap = eligibility_gap(subscribers, watch_hours_12m)
    return {
        "subs_per_day": round(gap["subscribers_needed"] / days, 2),
        "watch_hours_per_day": round(gap["watch_hours_needed"] / days, 2),
    }


def eligibility_date(
    subscribers: int,
    watch_hours_12m: float,
    subs_per_day: float,
    hours_per_day: float,
    start: Optional[date] = None,
) -> Optional[date]:
    """Return the calendar date the channel is expected to reach YPP thresholds.

    Converts :func:`days_to_eligibility` into a date counted from ``start``
    (today when omitted), which is easier to put in a planning note than a
    day count. Returns ``start`` itself when already eligible and ``None``
    when a remaining gap would never close at the given rates.

    Raises:
        ValueError: if any metric or growth rate is negative.
    """
    days = days_to_eligibility(subscribers, watch_hours_12m, subs_per_day, hours_per_day)
    if days is None:
        return None
    return (start or date.today()) + timedelta(days=days)


def limiting_requirement(
    subscribers: int,
    watch_hours_12m: float,
    subs_per_day: float,
    watch_hours_per_day: float,
) -> Optional[str]:
    """Return which YPP threshold will be met last at the given growth rates.

    Tells a creator where to focus: ``"subscribers"`` or ``"watch_hours"``.
    A gap with a zero growth rate never closes, so it always outranks one
    that does. Returns ``None`` when the channel already qualifies, and
    ``"both"`` when the two gaps close at the same time (or never do).

    Raises:
        ValueError: if any metric or growth rate is negative.
    """
    if subs_per_day < 0 or watch_hours_per_day < 0:
        raise ValueError("daily growth rates must be non-negative")
    gap = eligibility_gap(subscribers, watch_hours_12m)

    def days_to_close(needed: float, rate: float) -> float:
        if needed <= 0:
            return 0.0
        return needed / rate if rate else math.inf

    subs_days = days_to_close(gap["subscribers_needed"], subs_per_day)
    hours_days = days_to_close(gap["watch_hours_needed"], watch_hours_per_day)
    if subs_days == hours_days:
        return "both" if subs_days else None
    return "subscribers" if subs_days > hours_days else "watch_hours"
