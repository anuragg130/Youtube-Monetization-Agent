"""Subscriber milestones that creators commonly track."""
import datetime
import math
from typing import Dict, List, Optional, Sequence, Tuple

MILESTONES = (100, 500, 1_000, 10_000, 100_000, 1_000_000, 10_000_000)


def next_milestone(subscribers: int) -> Optional[int]:
    """Return the next subscriber milestone above ``subscribers``.

    Returns ``None`` once every milestone in :data:`MILESTONES` is passed.

    Raises:
        ValueError: if ``subscribers`` is negative.
    """
    if subscribers < 0:
        raise ValueError("subscribers must be non-negative")
    for milestone in MILESTONES:
        if subscribers < milestone:
            return milestone
    return None


def milestone_progress(subscribers: int) -> Tuple[Optional[int], float]:
    """Return ``(next_milestone, percent)`` progress from the previous milestone.

    For example 750 subscribers sits between 500 and 1,000, giving
    ``(1000, 50.0)``. Past the final milestone the result is ``(None, 100.0)``.
    """
    target = next_milestone(subscribers)
    if target is None:
        return None, 100.0
    index = MILESTONES.index(target)
    previous = MILESTONES[index - 1] if index else 0
    return target, round((subscribers - previous) / (target - previous) * 100, 1)


def days_to_next_milestone(subscribers: int, subs_per_day: float) -> Optional[int]:
    """Estimate whole days until :func:`next_milestone` at a steady daily gain.

    For example 750 subscribers growing by 20 a day reach 1,000 in 13 days.
    Returns ``None`` when there is no further milestone or ``subs_per_day``
    is not positive, since the milestone would never be reached.

    Raises:
        ValueError: if ``subscribers`` is negative.
    """
    target = next_milestone(subscribers)
    if target is None or subs_per_day <= 0:
        return None
    return math.ceil((target - subscribers) / subs_per_day)


def milestones_reached(subscribers: int) -> List[int]:
    """Return every milestone in :data:`MILESTONES` already reached, ascending.

    A milestone counts as reached once ``subscribers`` equals it, so exactly
    1,000 subscribers includes ``1000``. Complements :func:`next_milestone`,
    which looks at the one still ahead.

    Raises:
        ValueError: if ``subscribers`` is negative.
    """
    if subscribers < 0:
        raise ValueError("subscribers must be non-negative")
    return [milestone for milestone in MILESTONES if subscribers >= milestone]


def milestones_between(start: int, end: int) -> List[int]:
    """Return the milestones crossed while growing from ``start`` to ``end``.

    A milestone counts when ``start < milestone <= end``, so a channel that
    was already at 1,000 subscribers does not "cross" 1,000 again. Handy for
    a weekly recap of what the channel unlocked.

    Raises:
        ValueError: if either count is negative or ``end`` is below ``start``.
    """
    if start < 0 or end < 0:
        raise ValueError("subscriber counts must be non-negative")
    if end < start:
        raise ValueError("end must not be below start")
    return [milestone for milestone in MILESTONES if start < milestone <= end]


def milestone_days(daily_subscribers: Sequence[int]) -> Dict[int, int]:
    """Map each milestone to the first day index on which it was reached.

    Only milestones crossed during the series count (see
    :func:`milestones_between`), so ``[90, 120, 480, 510]`` gives
    ``{100: 1, 500: 3}``. Subscriber dips followed by a recovery do not
    re-trigger a milestone. Useful for annotating growth charts.

    Raises:
        ValueError: if the series is empty or contains a negative count.
    """
    if not daily_subscribers:
        raise ValueError("daily_subscribers must not be empty")
    if any(count < 0 for count in daily_subscribers):
        raise ValueError("subscriber counts must be non-negative")
    reached: Dict[int, int] = {}
    high = daily_subscribers[0]
    for day, count in enumerate(daily_subscribers[1:], start=1):
        if count > high:
            for milestone in milestones_between(high, count):
                reached[milestone] = day
            high = count
    return reached


def days_between_milestones(daily_subscribers: Sequence[int]) -> Dict[int, int]:
    """Map each milestone after the first to the days taken since the previous one.

    Builds on :func:`milestone_days`: ``[90, 120, 480, 510, 1020]`` reaches
    100 on day 1, 500 on day 3 and 1,000 on day 4, giving ``{500: 2, 1000: 1}``.
    Shrinking gaps mean growth is accelerating. Milestones crossed on the same
    day get a gap of ``0``; fewer than two milestones give ``{}``.

    Raises:
        ValueError: if the series is empty or contains a negative count.
    """
    reached = sorted(milestone_days(daily_subscribers).items())
    return {
        milestone: day - previous_day
        for (_, previous_day), (milestone, day) in zip(reached, reached[1:])
    }


def next_milestone_date(
    subscribers: int, subs_per_day: float, today: Optional[datetime.date] = None
) -> Optional[datetime.date]:
    """Return the calendar date the next milestone is reached at a steady pace.

    Builds on :func:`days_to_next_milestone`; ``today`` defaults to the
    current date. Returns ``None`` when no milestone remains or growth is not
    positive. For example 750 subscribers at 20/day starting 2026-01-01 hit
    1,000 on 2026-01-14.
    """
    days = days_to_next_milestone(subscribers, subs_per_day)
    if days is None:
        return None
    start = today if today is not None else datetime.date.today()
    return start + datetime.timedelta(days=days)


def subscribers_to_next_milestone(subscribers: int) -> Optional[int]:
    """Return how many more subscribers are needed to hit :func:`next_milestone`.

    750 subscribers are ``250`` short of 1,000; exactly 1,000 counts as
    reached, so the gap is measured to 10,000 (``9000``). Returns ``None``
    once every milestone in :data:`MILESTONES` is passed.

    Raises:
        ValueError: if ``subscribers`` is negative.
    """
    target = next_milestone(subscribers)
    if target is None:
        return None
    return target - subscribers


def previous_milestone(subscribers: int) -> Optional[int]:
    """Return the highest milestone in :data:`MILESTONES` already reached.

    The counterpart to :func:`next_milestone`: 750 subscribers gives ``500``
    and exactly 1,000 gives ``1000``. Returns ``None`` before the first
    milestone is reached.

    Raises:
        ValueError: if ``subscribers`` is negative.
    """
    if subscribers < 0:
        raise ValueError("subscribers must be non-negative")
    reached = [milestone for milestone in MILESTONES if subscribers >= milestone]
    return reached[-1] if reached else None


def subscribers_since_milestone(subscribers: int) -> int:
    """Return how many subscribers were gained since :func:`previous_milestone`.

    750 subscribers are ``250`` past the 500 milestone and exactly 1,000 is
    ``0`` past 1,000. Before the first milestone the count is measured from
    zero, so 60 subscribers give ``60``. Pairs with
    :func:`subscribers_to_next_milestone` to show both sides of the gap.

    Raises:
        ValueError: if ``subscribers`` is negative.
    """
    reached = previous_milestone(subscribers)
    return subscribers - (reached or 0)


def milestones_remaining(subscribers: int) -> List[Tuple[int, int]]:
    """Return every milestone still ahead with the subscribers needed for each.

    Each entry is ``(milestone, subscribers_needed)`` in ascending order, so
    750 subscribers give ``[(1000, 250), (10000, 9250), ...]``. A milestone
    exactly reached counts as passed, matching :func:`next_milestone`. Once
    every milestone is passed the list is empty.

    Raises:
        ValueError: if ``subscribers`` is negative.
    """
    if subscribers < 0:
        raise ValueError("subscribers must be non-negative")
    return [(milestone, milestone - subscribers) for milestone in MILESTONES if milestone > subscribers]


def milestones_within(subscribers: int, subs_per_day: float, days: int) -> List[Tuple[int, int]]:
    """Return milestones reachable within ``days`` at a steady daily gain.

    Each entry is ``(milestone, day)``, where ``day`` is the first whole day
    on which the milestone is passed. For example 900 subscribers gaining
    50 a day reach 1,000 on day 2 but need far longer for 10,000. Returns
    an empty list when ``subs_per_day`` is not positive.

    Raises:
        ValueError: if ``subscribers`` or ``days`` is negative.
    """
    if subscribers < 0:
        raise ValueError("subscribers must be non-negative")
    if days < 0:
        raise ValueError("days must be non-negative")
    if subs_per_day <= 0:
        return []
    reachable = []
    for milestone in MILESTONES:
        if milestone <= subscribers:
            continue
        day = math.ceil((milestone - subscribers) / subs_per_day)
        if day > days:
            break
        reachable.append((milestone, day))
    return reachable


def subs_per_day_for_next_milestone(subscribers: int, days: int) -> Optional[float]:
    """Return the daily subscriber gain needed to reach :func:`next_milestone` within ``days``.

    The inverse of :func:`days_to_next_milestone`: 750 subscribers need
    ``25.0`` a day to hit 1,000 in 10 days. The result is rounded to two
    decimals and ``None`` once every milestone is passed.

    Raises:
        ValueError: if ``subscribers`` is negative or ``days`` is below 1.
    """
    if days < 1:
        raise ValueError("days must be at least 1")
    gap = subscribers_to_next_milestone(subscribers)
    if gap is None:
        return None
    return round(gap / days, 2)


def slowest_milestone_gap(daily_subscribers: Sequence[int]) -> Optional[Tuple[int, int]]:
    """Return ``(milestone, days)`` for the milestone that took longest to reach.

    Uses the gaps from :func:`days_between_milestones`, so the very first
    milestone in the series is not ranked (there is no earlier one to
    measure from). ``[90, 120, 200, 300, 480, 510, 1020]`` reaches 100 on
    day 1, 500 on day 5 and 1,000 on day 6, giving ``(500, 4)``. Ties go to
    the smaller milestone. Returns ``None`` when fewer than two milestones
    were crossed.

    Raises:
        ValueError: if the series is empty or contains a negative count.
    """
    gaps = days_between_milestones(daily_subscribers)
    if not gaps:
        return None
    milestone = max(sorted(gaps), key=lambda m: gaps[m])
    return milestone, gaps[milestone]


def fastest_milestone_gap(daily_subscribers: Sequence[int]) -> Optional[Tuple[int, int]]:
    """Return ``(milestone, days)`` for the milestone reached quickest after the previous one.

    The counterpart of :func:`slowest_milestone_gap`, built on the same
    gaps from :func:`days_between_milestones`.
    ``[90, 120, 200, 300, 480, 510, 1020]`` reaches 500 four days after 100
    and 1,000 one day after 500, giving ``(1000, 1)``. Ties go to the smaller
    milestone. Returns ``None`` when fewer than two milestones were crossed.

    Raises:
        ValueError: if the series is empty or contains a negative count.
    """
    gaps = days_between_milestones(daily_subscribers)
    if not gaps:
        return None
    milestone = min(sorted(gaps), key=lambda m: gaps[m])
    return milestone, gaps[milestone]


def average_milestone_gap(daily_subscribers: Sequence[int]) -> Optional[float]:
    """Return the mean number of days between consecutive milestones.

    Averages the gaps from :func:`days_between_milestones`, sitting between
    :func:`fastest_milestone_gap` and :func:`slowest_milestone_gap`.
    ``[90, 120, 200, 300, 480, 510, 1020]`` takes 4 days from 100 to 500 and
    1 day from 500 to 1,000, giving ``2.5``. Returns ``None`` when fewer than
    two milestones were crossed.

    Raises:
        ValueError: if the series is empty or contains a negative count.
    """
    gaps = days_between_milestones(daily_subscribers)
    if not gaps:
        return None
    return round(sum(gaps.values()) / len(gaps), 2)


def milestone_dates_within(
    subscribers: int,
    subs_per_day: float,
    days: int,
    today: Optional[datetime.date] = None,
) -> List[Tuple[int, datetime.date]]:
    """Return ``(milestone, date)`` for every milestone reachable within ``days``.

    A calendar view of :func:`milestones_within`, extending
    :func:`next_milestone_date` past the next milestone so a creator can plan
    celebration videos for the whole horizon. ``today`` defaults to the
    current date. 900 subscribers gaining 50/day from 2026-01-01 with a
    one-year horizon give ``[(1000, 2026-01-03), (10000, 2026-07-02)]``.

    Raises:
        ValueError: if ``subscribers`` or ``days`` is negative.
    """
    start = today if today is not None else datetime.date.today()
    return [
        (milestone, start + datetime.timedelta(days=day))
        for milestone, day in milestones_within(subscribers, subs_per_day, days)
    ]


def days_since_last_milestone(daily_subscribers: Sequence[int]) -> Optional[int]:
    """Return how many days have passed since the most recent milestone was reached.

    Measured from the day found by :func:`milestone_days` to the last entry in
    the series, so comparing it with :func:`average_milestone_gap` shows
    whether the next milestone is overdue. ``[90, 120, 200, 480, 510]``
    reaches 500 on day 4 and ends on day 4, giving ``0``; adding two more
    days without a crossing gives ``2``. Returns ``None`` when no milestone
    was crossed during the series.

    Raises:
        ValueError: if the series is empty or contains a negative count.
    """
    reached = milestone_days(daily_subscribers)
    if not reached:
        return None
    return len(daily_subscribers) - 1 - max(reached.values())
