"""YPP eligibility via the Shorts path (subscribers + 90-day Shorts views)."""
import math
from typing import Dict, List, Optional, Sequence

from ytagent.eligibility import SUBSCRIBER_THRESHOLD

SHORTS_VIEWS_THRESHOLD = 10_000_000


def is_shorts_eligible(subscribers: int, shorts_views_90d: int) -> bool:
    """Return True if a channel qualifies through the Shorts route.

    The Shorts route needs the same 1,000 subscribers as the long-form route
    plus 10 million valid public Shorts views in the last 90 days.

    Raises:
        ValueError: if either metric is negative.
    """
    if subscribers < 0 or shorts_views_90d < 0:
        raise ValueError("subscribers and shorts views must be non-negative")
    return subscribers >= SUBSCRIBER_THRESHOLD and shorts_views_90d >= SHORTS_VIEWS_THRESHOLD


def shorts_gap(subscribers: int, shorts_views_90d: int) -> Dict[str, int]:
    """Return subscribers and Shorts views still needed (0 once met)."""
    if subscribers < 0 or shorts_views_90d < 0:
        raise ValueError("subscribers and shorts views must be non-negative")
    return {
        "subscribers_needed": max(0, SUBSCRIBER_THRESHOLD - subscribers),
        "shorts_views_needed": max(0, SHORTS_VIEWS_THRESHOLD - shorts_views_90d),
    }


def shorts_progress_percent(subscribers: int, shorts_views_90d: int) -> Dict[str, float]:
    """Return progress toward each Shorts-route threshold as a percentage.

    Mirrors :func:`ytagent.progress.progress_percent` for the Shorts path.
    Each value is capped at 100.0 and rounded to one decimal place.

    Raises:
        ValueError: if either metric is negative.
    """
    if subscribers < 0 or shorts_views_90d < 0:
        raise ValueError("subscribers and shorts views must be non-negative")
    return {
        "subscribers": round(min(100.0, subscribers / SUBSCRIBER_THRESHOLD * 100), 1),
        "shorts_views": round(min(100.0, shorts_views_90d / SHORTS_VIEWS_THRESHOLD * 100), 1),
    }


def days_to_shorts_eligibility(
    subscribers: int,
    shorts_views_90d: int,
    subs_per_day: float,
    shorts_views_per_day: float,
) -> Optional[int]:
    """Estimate whole days until both Shorts-route thresholds are met.

    The Shorts counterpart of :func:`ytagent.progress.days_to_eligibility`.
    Assumes steady daily growth and ignores views ageing out of the 90-day
    window. Returns 0 if already eligible, or ``None`` when a remaining gap
    has a zero growth rate and would never close.

    Raises:
        ValueError: if any metric or growth rate is negative.
    """
    if subs_per_day < 0 or shorts_views_per_day < 0:
        raise ValueError("daily growth rates must be non-negative")
    gap = shorts_gap(subscribers, shorts_views_90d)
    days = 0
    for needed, rate in (
        (gap["subscribers_needed"], subs_per_day),
        (gap["shorts_views_needed"], shorts_views_per_day),
    ):
        if needed <= 0:
            continue
        if rate == 0:
            return None
        days = max(days, math.ceil(needed / rate))
    return days


SHORTS_WINDOW_DAYS = 90


def shorts_pace_ratio(shorts_views_90d: int) -> float:
    """Return the channel's daily Shorts pace relative to the sustaining pace.

    The 10M-view requirement is a rolling 90-day window, so staying eligible
    means averaging about 111,112 Shorts views a day. A ratio of ``1.0`` is
    exactly that pace, ``0.5`` is half of it, and anything at or above
    ``1.0`` keeps the window full as old views age out. Rounded to two
    decimals.

    Raises:
        ValueError: if ``shorts_views_90d`` is negative.
    """
    if shorts_views_90d < 0:
        raise ValueError("shorts views must be non-negative")
    needed_per_day = math.ceil(SHORTS_VIEWS_THRESHOLD / SHORTS_WINDOW_DAYS)
    current_per_day = shorts_views_90d / SHORTS_WINDOW_DAYS
    return round(current_per_day / needed_per_day, 2)


def shorts_views_needed_per_day(shorts_views_90d: int, days: int) -> int:
    """Return the extra Shorts views per day needed to hit 10M within ``days``.

    Assumes the current 90-day total holds steady, so it is a lower bound
    when older views are about to age out. Returns 0 once the threshold is
    already met.

    Raises:
        ValueError: if ``shorts_views_90d`` is negative or ``days`` is not positive.
    """
    if shorts_views_90d < 0:
        raise ValueError("shorts views must be non-negative")
    if days <= 0:
        raise ValueError("days must be positive")
    remaining = max(0, SHORTS_VIEWS_THRESHOLD - shorts_views_90d)
    return math.ceil(remaining / days)


def shorts_views_surplus(shorts_views_90d: int) -> int:
    """Return how many 90-day Shorts views sit above the 10M threshold.

    The flip side of :func:`shorts_gap`: once a channel qualifies, this is
    the cushion of views that can age out of the rolling window before
    Shorts-route eligibility is lost. Returns 0 when below the threshold.

    Raises:
        ValueError: if ``shorts_views_90d`` is negative.
    """
    if shorts_views_90d < 0:
        raise ValueError("shorts views must be non-negative")
    return max(0, shorts_views_90d - SHORTS_VIEWS_THRESHOLD)


def shorts_route_summary(subscribers: int, shorts_views_90d: int) -> Dict[str, object]:
    """Bundle the Shorts-route checks into a single report-friendly dict.

    Combines :func:`is_shorts_eligible`, :func:`shorts_gap`,
    :func:`shorts_progress_percent`, :func:`shorts_pace_ratio` and
    :func:`shorts_views_surplus` so callers such as the CLI can render the
    whole Shorts picture from one call.

    Raises:
        ValueError: if either metric is negative.
    """
    summary: Dict[str, object] = {"eligible": is_shorts_eligible(subscribers, shorts_views_90d)}
    summary.update(shorts_gap(subscribers, shorts_views_90d))
    summary["progress"] = shorts_progress_percent(subscribers, shorts_views_90d)
    summary["pace_ratio"] = shorts_pace_ratio(shorts_views_90d)
    summary["views_surplus"] = shorts_views_surplus(shorts_views_90d)
    return summary


def trailing_shorts_views(daily_views: Sequence[int]) -> List[int]:
    """Return the rolling 90-day Shorts view total for each day.

    Entry ``i`` sums ``daily_views`` over the 90 days ending on day ``i``
    (fewer at the start of the series), which is the figure YouTube checks
    against the 10M Shorts-route threshold. Feed the last value into
    :func:`is_shorts_eligible` or :func:`shorts_route_summary`.

    Raises:
        ValueError: if any daily view count is negative.
    """
    if any(v < 0 for v in daily_views):
        raise ValueError("daily shorts views must be non-negative")
    totals: List[int] = []
    running = 0
    for i, views in enumerate(daily_views):
        running += views
        if i >= SHORTS_WINDOW_DAYS:
            running -= daily_views[i - SHORTS_WINDOW_DAYS]
        totals.append(running)
    return totals


def limiting_shorts_requirement(
    subscribers: int,
    shorts_views_90d: int,
    subs_per_day: float,
    shorts_views_per_day: float,
) -> Optional[str]:
    """Return which Shorts-route threshold will be met last at the given rates.

    The Shorts counterpart of :func:`ytagent.progress.limiting_requirement`:
    ``"subscribers"`` or ``"shorts_views"`` says where to focus. A gap with
    a zero growth rate never closes, so it outranks one that does. Returns
    ``None`` when already eligible and ``"both"`` when the gaps close on the
    same day (or neither ever does).

    Raises:
        ValueError: if any metric or growth rate is negative.
    """
    if subs_per_day < 0 or shorts_views_per_day < 0:
        raise ValueError("daily growth rates must be non-negative")
    gap = shorts_gap(subscribers, shorts_views_90d)

    def days_to_close(needed: int, rate: float) -> float:
        if needed <= 0:
            return 0.0
        return needed / rate if rate else math.inf

    subs_days = days_to_close(gap["subscribers_needed"], subs_per_day)
    views_days = days_to_close(gap["shorts_views_needed"], shorts_views_per_day)
    if subs_days == views_days:
        return "both" if subs_days else None
    return "subscribers" if subs_days > views_days else "shorts_views"


def first_shorts_threshold_day(
    daily_views: Sequence[int], threshold: int = SHORTS_VIEWS_THRESHOLD
) -> Optional[int]:
    """Return the first day index whose rolling 90-day Shorts views reach ``threshold``.

    Scans :func:`trailing_shorts_views`, so it answers "on which day did the
    channel first clear the 10M Shorts-view bar?" for a historical export.
    Returns ``None`` if the threshold is never reached. A custom
    ``threshold`` makes it easy to track intermediate goals (e.g. 5M).

    Raises:
        ValueError: if ``threshold`` is not positive or any daily count is negative.
    """
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    for day, total in enumerate(trailing_shorts_views(daily_views)):
        if total >= threshold:
            return day
    return None


def days_above_shorts_threshold(
    daily_views: Sequence[int], threshold: int = SHORTS_VIEWS_THRESHOLD
) -> int:
    """Return how many days the rolling 90-day Shorts views were at or above ``threshold``.

    Where :func:`first_shorts_threshold_day` says *when* the bar was first
    cleared, this says how consistently the channel has held it since, which
    matters because the 90-day window can slip back below 10M after a viral
    spike ages out. With ``threshold=100``, ``[60, 50, 0, 0]`` has trailing
    totals ``[60, 110, 110, 110]``, giving ``3``.

    Raises:
        ValueError: if ``threshold`` is not positive or any daily count is negative.
    """
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    return sum(1 for total in trailing_shorts_views(daily_views) if total >= threshold)


def shorts_threshold_loss_days(
    daily_views: Sequence[int], threshold: int = SHORTS_VIEWS_THRESHOLD
) -> List[int]:
    """Return the day indices where the rolling 90-day Shorts views fell back below ``threshold``.

    Pairs with :func:`days_above_shorts_threshold`: each index marks a day
    whose trailing total dropped under the bar after being at or above it the
    day before, i.e. the moment the Shorts route was lost. With
    ``threshold=100``, ``[100, 0, 0]`` never drops (the window still holds the
    100 views), while a 90-day-old spike ageing out produces one loss day.

    Raises:
        ValueError: if ``threshold`` is not positive or any daily count is negative.
    """
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    totals = trailing_shorts_views(daily_views)
    return [
        day
        for day in range(1, len(totals))
        if totals[day - 1] >= threshold > totals[day]
    ]


def shorts_threshold_regain_days(
    daily_views: Sequence[int], threshold: int = SHORTS_VIEWS_THRESHOLD
) -> List[int]:
    """Return the day indices where the rolling 90-day Shorts views climbed back to ``threshold``.

    The counterpart of :func:`shorts_threshold_loss_days`: each index marks a
    day whose trailing total reached the bar after sitting below it the day
    before. The very first crossing counts too, so the first entry (if any)
    equals :func:`first_shorts_threshold_day` unless the series starts above
    the bar. With ``threshold=100``, ``[40, 70, 0]`` gives ``[1]``.

    Raises:
        ValueError: if ``threshold`` is not positive or any daily count is negative.
    """
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    totals = trailing_shorts_views(daily_views)
    return [
        day
        for day in range(1, len(totals))
        if totals[day - 1] < threshold <= totals[day]
    ]


def longest_shorts_threshold_streak(
    daily_views: Sequence[int], threshold: int = SHORTS_VIEWS_THRESHOLD
) -> int:
    """Return the most consecutive days the rolling 90-day Shorts views stayed at or above ``threshold``.

    :func:`days_above_shorts_threshold` counts qualifying days in total; this
    shows the longest unbroken stretch, which tells apart a channel that held
    the bar for a season from one that flickered across it. With
    ``threshold=100``, ``[60, 50, 0, 0]`` has trailing totals
    ``[60, 110, 110, 110]``, giving ``3``.

    Raises:
        ValueError: if ``threshold`` is not positive or any daily count is negative.
    """
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    best = current = 0
    for total in trailing_shorts_views(daily_views):
        current = current + 1 if total >= threshold else 0
        best = max(best, current)
    return best


def shorts_threshold_day_share(
    daily_views: Sequence[int], threshold: int = SHORTS_VIEWS_THRESHOLD
) -> float:
    """Return the percentage of days the rolling 90-day Shorts views met ``threshold``.

    Normalises :func:`days_above_shorts_threshold` by the length of the
    series so channels tracked over different periods can be compared. With
    ``threshold=100``, ``[60, 50, 0, 0]`` has trailing totals
    ``[60, 110, 110, 110]``, giving ``75.0``. An empty series gives ``0.0``.
    Rounded to two decimals.

    Raises:
        ValueError: if ``threshold`` is not positive or any daily count is negative.
    """
    if not daily_views:
        if threshold <= 0:
            raise ValueError("threshold must be positive")
        return 0.0
    qualifying = days_above_shorts_threshold(daily_views, threshold)
    return round(qualifying / len(daily_views) * 100, 2)
