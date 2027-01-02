"""Derive growth rates from historical channel metric snapshots."""
import math
import statistics
from typing import List, Optional, Sequence, Tuple


def daily_changes(counts: Sequence[float]) -> List[float]:
    """Return day-over-day differences for a series of daily totals."""
    if len(counts) < 2:
        raise ValueError("need at least two daily values")
    return [later - earlier for earlier, later in zip(counts, counts[1:])]


def average_daily_growth(counts: Sequence[float]) -> float:
    """Return the mean daily gain across ``counts`` (may be negative).

    The result can be fed into :func:`ytagent.progress.days_to_eligibility`.
    """
    return round(statistics.mean(daily_changes(counts)), 2)


def median_daily_growth(counts: Sequence[float]) -> float:
    """Return the median daily gain, which is robust to one-off viral spikes."""
    return round(statistics.median(daily_changes(counts)), 2)


def percent_growth(counts: Sequence[float]) -> float:
    """Return the overall percentage change from the first to the last value.

    For example ``[800, 1000]`` gives ``25.0``. Useful for summarising how
    quickly subscribers or watch hours grew over a reporting window.

    Raises:
        ValueError: if fewer than two values are given or the first is not positive.
    """
    if len(counts) < 2:
        raise ValueError("need at least two daily values")
    if counts[0] <= 0:
        raise ValueError("first value must be positive")
    return round((counts[-1] - counts[0]) / counts[0] * 100, 2)


def rolling_average(counts: Sequence[float], window: int = 7) -> List[float]:
    """Return the trailing moving average of ``counts`` over ``window`` days.

    Smooths noisy daily totals (e.g. views or new subscribers) so that
    weekly trends are easier to spot. The result has
    ``len(counts) - window + 1`` values.

    Raises:
        ValueError: if ``window`` is not positive or exceeds the series length.
    """
    if window < 1:
        raise ValueError("window must be at least 1")
    if window > len(counts):
        raise ValueError("window must not exceed the number of values")
    return [
        round(statistics.mean(counts[i : i + window]), 2)
        for i in range(len(counts) - window + 1)
    ]


def peak_daily_gain(counts: Sequence[float]) -> Tuple[int, float]:
    """Return ``(day_index, gain)`` for the largest day-over-day increase.

    ``day_index`` refers to the position in ``counts`` where the gain landed,
    so ``[100, 105, 180, 190]`` gives ``(2, 75)``. Useful for spotting the
    upload or shout-out that drove a growth spike. Ties keep the earliest day.

    Raises:
        ValueError: if fewer than two values are given.
    """
    changes = daily_changes(counts)
    best = max(range(len(changes)), key=lambda i: changes[i])
    return best + 1, changes[best]


def weekly_totals(daily_values: Sequence[float], week_length: int = 7) -> List[float]:
    """Sum daily values (e.g. new subscribers or views) into consecutive weeks.

    A trailing partial week is included as its own total, so 10 days of data
    produce two values: days 1-7 and days 8-10.

    Raises:
        ValueError: if ``daily_values`` is empty or ``week_length`` < 1.
    """
    if not daily_values:
        raise ValueError("daily_values must not be empty")
    if week_length < 1:
        raise ValueError("week_length must be at least 1")
    return [
        round(sum(daily_values[i : i + week_length]), 2)
        for i in range(0, len(daily_values), week_length)
    ]


def longest_growth_streak(counts: Sequence[float]) -> int:
    """Return the longest run of consecutive days with a positive gain.

    Flat or declining days break the streak, so ``[10, 12, 15, 15, 18]``
    gives ``2``. A quick consistency signal to pair with
    :func:`average_daily_growth`, which can hide stalls behind one big day.

    Raises:
        ValueError: if fewer than two values are given.
    """
    best = current = 0
    for change in daily_changes(counts):
        current = current + 1 if change > 0 else 0
        best = max(best, current)
    return best


def growth_streaks(counts: Sequence[float]) -> List[int]:
    """Return the length of every run of consecutive days with a positive gain.

    Where :func:`longest_growth_streak` keeps only the best run, this lists
    each one in order: ``[10, 12, 15, 15, 18, 17, 19, 20, 21]`` gives
    ``[2, 1, 3]``. Many short runs suggest bursty uploads, while a few long
    ones point at steady organic growth. A series that never rises gives
    ``[]``.

    Raises:
        ValueError: if fewer than two values are given.
    """
    streaks: List[int] = []
    current = 0
    for change in daily_changes(counts):
        if change > 0:
            current += 1
        elif current:
            streaks.append(current)
            current = 0
    if current:
        streaks.append(current)
    return streaks


def longest_decline_streak(counts: Sequence[float]) -> int:
    """Return the longest run of consecutive days where the total dropped.

    The counterpart of :func:`longest_growth_streak`: flat or rising days
    break the run, so ``[500, 498, 495, 495, 490, 489]`` gives ``2``. A long
    streak usually points at sustained churn rather than a one-off purge.

    Raises:
        ValueError: if fewer than two values are given.
    """
    best = current = 0
    for change in daily_changes(counts):
        current = current + 1 if change < 0 else 0
        best = max(best, current)
    return best


def project_value(counts: Sequence[float], days_ahead: int) -> float:
    """Linearly project a cumulative total ``days_ahead`` days past the last value.

    Uses :func:`average_daily_growth` as the slope, so ``[620, 640, 655, 690, 710]``
    projected 10 days ahead gives ``935.0``. Handy for "where will we be next
    month?" estimates of subscribers or watch hours.

    Raises:
        ValueError: if fewer than two values are given or ``days_ahead`` is negative.
    """
    if days_ahead < 0:
        raise ValueError("days_ahead must be non-negative")
    return round(counts[-1] + average_daily_growth(counts) * days_ahead, 2)


def compound_daily_growth_rate(counts: Sequence[float]) -> float:
    """Return the average compounded daily growth rate as a percentage.

    Unlike :func:`percent_growth`, this spreads the overall change evenly
    across each day, so ``[1000, 1100, 1210]`` gives ``10.0``. It is the
    daily equivalent of CAGR and is useful for comparing windows of
    different lengths.

    Raises:
        ValueError: if fewer than two values are given or any value is not positive.
    """
    if len(counts) < 2:
        raise ValueError("need at least two daily values")
    if min(counts) <= 0:
        raise ValueError("all values must be positive")
    days = len(counts) - 1
    return round(((counts[-1] / counts[0]) ** (1 / days) - 1) * 100, 2)


def growth_volatility(counts: Sequence[float]) -> float:
    """Return the sample standard deviation of day-over-day gains.

    A low value means steady growth; a high value means a few spikes or
    stalls dominate. Compare it with :func:`average_daily_growth` to judge
    how reliable a :func:`project_value` projection is. Two values (a single
    daily change) give ``0.0``.

    Raises:
        ValueError: if fewer than two values are given.
    """
    changes = daily_changes(counts)
    if len(changes) < 2:
        return 0.0
    return round(statistics.stdev(changes), 2)


def declining_days(counts: Sequence[float]) -> List[int]:
    """Return the indices of days where the total dropped from the day before.

    Indices point at the day the loss landed, matching :func:`peak_daily_gain`,
    so ``[500, 498, 510, 505, 505]`` gives ``[1, 3]``. Useful for spotting
    subscriber churn after a controversial upload or a bulk spam purge.

    Raises:
        ValueError: if fewer than two values are given.
    """
    return [day + 1 for day, change in enumerate(daily_changes(counts)) if change < 0]


def flat_days(counts: Sequence[float]) -> List[int]:
    """Return the indices of days where the total did not change at all.

    The counterpart of :func:`declining_days`: ``[500, 500, 510, 510, 505]``
    gives ``[1, 3]``. A run of flat days often means analytics stopped
    updating or the channel went quiet between uploads.

    Raises:
        ValueError: if fewer than two values are given.
    """
    return [day + 1 for day, change in enumerate(daily_changes(counts)) if change == 0]


def positive_day_share(counts: Sequence[float]) -> float:
    """Return the percentage of day-over-day changes that were gains.

    ``[100, 110, 108, 120, 120]`` has two gains in four changes, giving
    ``50.0``. Complements :func:`declining_days` and :func:`flat_days` with a
    single consistency score that is easy to track week to week.

    Raises:
        ValueError: if fewer than two values are given.
    """
    changes = daily_changes(counts)
    gains = sum(1 for change in changes if change > 0)
    return round(gains / len(changes) * 100, 2)


def best_week(daily_values: Sequence[float], week_length: int = 7) -> Tuple[int, float]:
    """Return ``(week_index, total)`` for the strongest week of daily values.

    Weeks are built with :func:`weekly_totals`, so a trailing partial week
    is considered too. ``week_index`` is zero-based; ties keep the earliest
    week. Handy for finding which upload week drove the most new subscribers.

    Raises:
        ValueError: if ``daily_values`` is empty or ``week_length`` < 1.
    """
    totals = weekly_totals(daily_values, week_length)
    index = max(range(len(totals)), key=lambda i: totals[i])
    return index, totals[index]


def worst_week(daily_values: Sequence[float], week_length: int = 7) -> Tuple[int, float]:
    """Return ``(week_index, total)`` for the weakest week of daily values.

    The counterpart of :func:`best_week`: weeks come from
    :func:`weekly_totals` (a trailing partial week included), the index is
    zero-based and ties keep the earliest week. Note that a short trailing
    week naturally has a lower total, so trim it first if that matters.

    Raises:
        ValueError: if ``daily_values`` is empty or ``week_length`` < 1.
    """
    totals = weekly_totals(daily_values, week_length)
    index = min(range(len(totals)), key=lambda i: totals[i])
    return index, totals[index]


def largest_daily_drop(counts: Sequence[float]) -> Tuple[int, float]:
    """Return ``(day_index, change)`` for the biggest day-over-day decrease.

    The counterpart of :func:`peak_daily_gain`: ``day_index`` points at the
    day the loss landed, so ``[500, 498, 470, 480]`` gives ``(2, -28)``. If
    the total never fell, the smallest change is returned (zero or positive),
    so callers can check ``change < 0``. Ties keep the earliest day.

    Raises:
        ValueError: if fewer than two values are given.
    """
    changes = daily_changes(counts)
    worst = min(range(len(changes)), key=lambda i: changes[i])
    return worst + 1, changes[worst]


def days_since_peak(counts: Sequence[float]) -> int:
    """Return how many days have passed since the series hit its highest value.

    ``0`` means the latest value is the (joint) all-time high, so the channel
    is still at its peak. ``[100, 140, 130, 120]`` gives ``2``. When the peak
    value occurs more than once, the most recent occurrence is used.

    Raises:
        ValueError: if ``counts`` is empty.
    """
    if not counts:
        raise ValueError("counts must not be empty")
    peak = max(counts)
    last_peak = max(i for i, value in enumerate(counts) if value == peak)
    return len(counts) - 1 - last_peak


def max_drawdown_percent(counts: Sequence[float]) -> float:
    """Return the largest peak-to-trough fall in ``counts`` as a percentage.

    Measures the worst setback relative to the running high, e.g. a channel
    that peaked at 1,000 subscribers and later dipped to 900 has a drawdown
    of ``10.0``. ``[800, 1000, 950, 900, 1100]`` gives ``10.0``. A series that
    never falls below a previous high returns ``0.0``.

    Raises:
        ValueError: if ``counts`` is empty or contains a non-positive value.
    """
    if not counts:
        raise ValueError("counts must not be empty")
    if any(value <= 0 for value in counts):
        raise ValueError("all values must be positive")
    running_high = counts[0]
    worst = 0.0
    for value in counts:
        running_high = max(running_high, value)
        worst = max(worst, (running_high - value) / running_high * 100)
    return round(worst, 2)


def growth_acceleration(counts: Sequence[float]) -> float:
    """Return how much the average daily gain changed between halves of ``counts``.

    The daily changes are split into an earlier and a later half (the middle
    change is dropped when the count is odd) and the earlier average is
    subtracted from the later one. A positive result means growth is speeding
    up: ``[100, 110, 120, 140, 160]`` gives ``10.0`` (gains of 10 then 20).

    Raises:
        ValueError: if ``counts`` has fewer than three values.
    """
    if len(counts) < 3:
        raise ValueError("need at least three values to measure acceleration")
    changes = daily_changes(counts)
    half = len(changes) // 2
    earlier = changes[:half]
    later = changes[-half:]
    return round(statistics.mean(later) - statistics.mean(earlier), 2)


def longest_drawdown_days(counts: Sequence[float]) -> int:
    """Return the longest run of consecutive days spent below a previous high.

    Complements :func:`max_drawdown_percent`, which measures how deep the
    worst setback was, by measuring how long the channel stayed under water.
    A day counts as recovered once the value reaches the running high again.
    ``[100, 120, 110, 115, 125, 90]`` gives ``2``; a series that only ever
    rises or stays flat gives ``0``.

    Raises:
        ValueError: if ``counts`` is empty.
    """
    if not counts:
        raise ValueError("counts must not be empty")
    running_high = counts[0]
    current = longest = 0
    for value in counts:
        if value >= running_high:
            running_high = value
            current = 0
        else:
            current += 1
            longest = max(longest, current)
    return longest


def above_average_days(counts: Sequence[float]) -> List[int]:
    """Return indices of daily changes that beat the mean daily gain.

    Index ``i`` refers to the change from ``counts[i]`` to ``counts[i + 1]``,
    matching :func:`declining_days`. Useful for finding which uploads or
    promotions drove unusually strong days.

    Raises:
        ValueError: if fewer than two daily values are given.
    """
    changes = daily_changes(counts)
    mean = statistics.mean(changes)
    return [i for i, change in enumerate(changes) if change > mean]


def below_average_days(counts: Sequence[float]) -> List[int]:
    """Return indices of daily changes that fall short of the mean daily gain.

    The counterpart to :func:`above_average_days`; index ``i`` refers to the
    change from ``counts[i]`` to ``counts[i + 1]``. Useful for spotting
    weak days worth investigating (missed uploads, algorithm dips).

    Raises:
        ValueError: if fewer than two daily values are given.
    """
    changes = daily_changes(counts)
    mean = statistics.mean(changes)
    return [i for i, change in enumerate(changes) if change < mean]


def daily_percent_changes(counts: Sequence[float]) -> List[float]:
    """Return the day-over-day percentage change for each pair of values.

    ``[100, 110, 99]`` gives ``[10.0, -10.0]``. Unlike :func:`daily_changes`,
    the result is comparable across small and large channels.

    Raises:
        ValueError: if fewer than two values are given or any value other
            than the last is not positive.
    """
    if len(counts) < 2:
        raise ValueError("need at least two daily values")
    if any(value <= 0 for value in counts[:-1]):
        raise ValueError("values used as a baseline must be positive")
    return [round((later - earlier) / earlier * 100, 2) for earlier, later in zip(counts, counts[1:])]


def recent_average_growth(counts: Sequence[float], days: int = 7) -> float:
    """Return the mean daily gain over only the last ``days`` changes.

    The whole-history :func:`average_daily_growth` can hide a recent
    slowdown or surge; this looks at the trailing window instead. If fewer
    than ``days`` changes exist, all of them are used.

    Raises:
        ValueError: if ``days`` is not positive or fewer than two values are given.
    """
    if days <= 0:
        raise ValueError("days must be positive")
    changes = daily_changes(counts)
    return round(statistics.mean(changes[-days:]), 2)


def growth_momentum(counts: Sequence[float], days: int = 7) -> float:
    """Compare the average gain of the last ``days`` changes with the ``days`` before.

    Returns the percent change between the two windows' mean daily gains:
    ``25.0`` means the channel is growing a quarter faster than in the
    previous window, a negative value means it has slowed. Extends
    :func:`recent_average_growth` with a built-in point of comparison.

    Raises:
        ValueError: if ``days`` is not positive, there are fewer than
            ``2 * days`` daily changes, or the earlier window's mean is not positive.
    """
    if days <= 0:
        raise ValueError("days must be positive")
    changes = daily_changes(counts)
    if len(changes) < 2 * days:
        raise ValueError("need at least two full windows of daily changes")
    recent = statistics.mean(changes[-days:])
    previous = statistics.mean(changes[-2 * days:-days])
    if previous <= 0:
        raise ValueError("previous window must have a positive average gain")
    return round((recent - previous) / previous * 100, 2)


def doubling_time_days(counts: Sequence[float]) -> Optional[float]:
    """Return how many days the channel takes to double at its compounded pace.

    Uses the same compounded rate as :func:`compound_daily_growth_rate` but
    without rounding, so ``[1000, 1100, 1210]`` (10% a day) gives ``7.27``.
    Returns ``None`` when the series did not grow, since it will never double.

    Raises:
        ValueError: if fewer than two values are given or any value is not positive.
    """
    if len(counts) < 2:
        raise ValueError("need at least two daily values")
    if min(counts) <= 0:
        raise ValueError("all values must be positive")
    if counts[-1] <= counts[0]:
        return None
    daily_factor = (counts[-1] / counts[0]) ** (1 / (len(counts) - 1))
    return round(math.log(2) / math.log(daily_factor), 2)


def days_to_multiple(counts: Sequence[float], multiple: float = 2.0) -> Optional[float]:
    """Return how many days the channel takes to grow by ``multiple`` times.

    Generalises :func:`doubling_time_days` to any target ratio, e.g.
    ``multiple=10`` for "how long until ten times the audience" at the
    compounded pace seen so far. Returns ``None`` when the series did not grow.

    Raises:
        ValueError: if ``multiple`` is not above 1, fewer than two values are
            given, or any value is not positive.
    """
    if multiple <= 1:
        raise ValueError("multiple must be greater than 1")
    if len(counts) < 2:
        raise ValueError("need at least two daily values")
    if min(counts) <= 0:
        raise ValueError("all values must be positive")
    if counts[-1] <= counts[0]:
        return None
    daily_factor = (counts[-1] / counts[0]) ** (1 / (len(counts) - 1))
    return round(math.log(multiple) / math.log(daily_factor), 2)


def longest_flat_streak(counts: Sequence[float]) -> int:
    """Return the longest run of consecutive days where the total did not move.

    Complements :func:`flat_days` by measuring how long the channel stalled:
    ``[500, 500, 500, 510, 510, 505]`` gives ``2``. A multi-day streak is a
    strong hint that analytics stopped updating or uploads paused.

    Raises:
        ValueError: if fewer than two values are given.
    """
    best = current = 0
    for change in daily_changes(counts):
        current = current + 1 if change == 0 else 0
        best = max(best, current)
    return best


def daily_gain_percentile(counts: Sequence[float], percentile: float) -> float:
    """Return the given percentile of day-over-day gains (nearest-rank).

    ``percentile=90`` answers "how big is a good day?", while a low
    percentile shows how bad a typical slow day gets. For example the gains
    of ``[0, 10, 30, 35, 85]`` are ``[10, 20, 5, 50]`` and the 75th
    percentile is ``20``.

    Raises:
        ValueError: if fewer than two values are given or ``percentile`` is
            outside 0-100.
    """
    if not 0 <= percentile <= 100:
        raise ValueError("percentile must be between 0 and 100")
    gains = sorted(daily_changes(counts))
    rank = max(1, math.ceil(percentile / 100 * len(gains)))
    return gains[rank - 1]


def top_days_gain_share(counts: Sequence[float], n: int = 1) -> float:
    """Return the percentage of all positive daily gains made on the best ``n`` days.

    A high share means growth came from a few spikes (a viral upload or a
    shout-out) rather than steady accumulation. Losing days are ignored, so
    the gains of ``[100, 110, 200, 205, 215]`` are ``[10, 90, 5, 10]`` and
    the best day holds ``78.26`` percent of them. Returns 0.0 when no day
    gained anything.

    Raises:
        ValueError: if ``n`` is less than 1 or fewer than two values are given.
    """
    if n < 1:
        raise ValueError("n must be at least 1")
    gains = sorted((change for change in daily_changes(counts) if change > 0), reverse=True)
    total = sum(gains)
    if total == 0:
        return 0.0
    return round(sum(gains[:n]) / total * 100, 2)


def current_drawdown_percent(counts: Sequence[float]) -> float:
    """Return how far the latest value sits below the all-time high, in percent.

    Where :func:`max_drawdown_percent` reports the worst setback in history
    and :func:`days_since_peak` how long ago the high was set, this answers
    "how deep under water is the channel right now?". ``[800, 1000, 950, 900]``
    gives ``10.0``; a series ending at its peak gives ``0.0``.

    Raises:
        ValueError: if ``counts`` is empty or contains a non-positive value.
    """
    if not counts:
        raise ValueError("counts must not be empty")
    if any(value <= 0 for value in counts):
        raise ValueError("all values must be positive")
    peak = max(counts)
    return round((peak - counts[-1]) / peak * 100, 2)


def recovery_gain_percent(counts: Sequence[float]) -> float:
    """Return the percentage gain needed from the latest value to regain the peak.

    The companion to :func:`current_drawdown_percent`: a 10% drop needs more
    than a 10% climb to recover, because the gain is measured from the lower
    base. ``[800, 1000, 950, 900]`` gives ``11.11``; a series ending at its
    peak gives ``0.0``.

    Raises:
        ValueError: if ``counts`` is empty or contains a non-positive value.
    """
    if not counts:
        raise ValueError("counts must not be empty")
    if any(value <= 0 for value in counts):
        raise ValueError("all values must be positive")
    peak = max(counts)
    return round((peak - counts[-1]) / counts[-1] * 100, 2)


def best_growth_window(counts: Sequence[float], window: int = 7) -> Tuple[int, float]:
    """Return ``(start_day, total_gain)`` for the strongest ``window``-day stretch.

    Unlike :func:`best_week`, which only looks at fixed calendar-aligned
    weeks of daily values, this slides over every possible window of
    day-over-day gains in a series of cumulative totals, so a viral run that
    straddles two weeks is still found. ``start_day`` is the index into
    ``counts`` where the window begins. Ties keep the earliest window.

    Raises:
        ValueError: if ``window`` < 1 or there are fewer than ``window + 1`` values.
    """
    if window < 1:
        raise ValueError("window must be at least 1")
    if len(counts) < window + 1:
        raise ValueError("need at least window + 1 daily values")
    gains = [counts[i + window] - counts[i] for i in range(len(counts) - window)]
    start = max(range(len(gains)), key=lambda i: gains[i])
    return start, round(gains[start], 2)


def worst_growth_window(counts: Sequence[float], window: int = 7) -> Tuple[int, float]:
    """Return ``(start_day, total_gain)`` for the weakest ``window``-day stretch.

    The counterpart of :func:`best_growth_window`: it slides over every
    ``window``-day span of a series of cumulative totals and returns the one
    with the smallest gain, which may be negative when the channel lost
    subscribers. Use it to find a slump worth investigating, e.g. a gap in
    uploads. Ties keep the earliest window.

    Raises:
        ValueError: if ``window`` < 1 or there are fewer than ``window + 1`` values.
    """
    if window < 1:
        raise ValueError("window must be at least 1")
    if len(counts) < window + 1:
        raise ValueError("need at least window + 1 daily values")
    gains = [counts[i + window] - counts[i] for i in range(len(counts) - window)]
    start = min(range(len(gains)), key=lambda i: gains[i])
    return start, round(gains[start], 2)


def days_meeting_gain(counts: Sequence[float], threshold: float) -> int:
    """Return how many day-over-day gains reached at least ``threshold``.

    A list-based companion to :func:`ytagent.frame.days_meeting_target` for
    callers without a DataFrame. For example the gains of
    ``[100, 112, 118, 140, 150]`` are ``[12, 6, 22, 10]``, so three days met
    a target of ``10``.

    Raises:
        ValueError: if fewer than two values are given.
    """
    return sum(1 for gain in daily_changes(counts) if gain >= threshold)


def longest_gain_streak(counts: Sequence[float], threshold: float) -> int:
    """Return the most consecutive day-over-day gains of at least ``threshold``.

    A list-based companion to :func:`ytagent.frame.longest_target_streak` that
    extends :func:`days_meeting_gain` from "how many days" to "how many in a
    row". For example the gains of ``[100, 112, 125, 128, 140, 152]`` are
    ``[12, 13, 3, 12, 12]``, so the longest run meeting a target of ``10`` is
    two days.

    Raises:
        ValueError: if fewer than two values are given.
    """
    best = current = 0
    for gain in daily_changes(counts):
        current = current + 1 if gain >= threshold else 0
        best = max(best, current)
    return best


def longest_shortfall_streak(counts: Sequence[float], threshold: float) -> int:
    """Return the most consecutive day-over-day gains below ``threshold``.

    The mirror image of :func:`longest_gain_streak`: where that measures the
    best run of days hitting a growth target, this measures the worst run of
    days missing it, which is usually the stretch worth investigating. For
    example the gains of ``[100, 112, 115, 119, 140, 143]`` are
    ``[12, 3, 4, 21, 3]``, so the longest run below a target of ``10`` is two
    days.

    Raises:
        ValueError: if fewer than two values are given.
    """
    worst = current = 0
    for gain in daily_changes(counts):
        current = current + 1 if gain < threshold else 0
        worst = max(worst, current)
    return worst


def weekly_total_changes(daily_values: Sequence[float], week_length: int = 7) -> List[Optional[float]]:
    """Return the percentage change between consecutive full weeks of daily values.

    Groups ``daily_values`` (e.g. new subscribers or views per day) with
    :func:`weekly_totals` but drops a trailing partial week so it doesn't
    look like a sudden slump. A change after a week totalling zero is
    ``None`` because it can't be expressed as a percentage: 14 days of ``10``
    then ``15`` per day gives ``[50.0]``.

    Raises:
        ValueError: if ``daily_values`` is empty or ``week_length`` < 1.
    """
    totals = weekly_totals(daily_values, week_length)
    if len(daily_values) % week_length:
        totals = totals[:-1]
    return [
        None if previous == 0 else round((current - previous) / previous * 100, 2)
        for previous, current in zip(totals, totals[1:])
    ]


def new_high_days(counts: Sequence[float]) -> List[int]:
    """Return the indices of days that set a new all-time high.

    A day counts when its value is strictly above every earlier value, so
    the first day is never included (there is nothing to beat yet) and a
    plateau at the previous high does not count again. For example
    ``[100, 120, 115, 130, 130, 150]`` gives ``[1, 3, 5]``. Pair it with
    :func:`days_since_peak` to see how often a channel breaks records.

    Raises:
        ValueError: if ``counts`` is empty.
    """
    if not counts:
        raise ValueError("counts must not be empty")
    highs = []
    best = counts[0]
    for index, value in enumerate(counts[1:], start=1):
        if value > best:
            highs.append(index)
            best = value
    return highs


def longest_new_high_streak(counts: Sequence[float]) -> int:
    """Return the most consecutive days that each set a new all-time high.

    Builds on :func:`new_high_days`: ``[100, 120, 130, 125, 140, 150, 160]``
    sets records on days 1-2 and 4-6, giving ``3``. A series that never
    beats its first value gives ``0``.

    Raises:
        ValueError: if ``counts`` is empty.
    """
    longest = current = 0
    previous = None
    for index in new_high_days(counts):
        current = current + 1 if previous is not None and index == previous + 1 else 1
        longest = max(longest, current)
        previous = index
    return longest


def gain_to_loss_ratio(counts: Sequence[float]) -> Optional[float]:
    """Return total day-over-day gains divided by total day-over-day losses.

    A ratio of ``3.0`` means the channel gained three subscribers for every
    one it lost along the way, which separates steady growth from a noisy
    series that merely ends higher. ``[100, 130, 120, 150]`` has gains of 60
    and losses of 10, giving ``6.0``. Returns ``None`` when nothing was lost,
    since the ratio is unbounded. Rounded to two decimals.

    Raises:
        ValueError: if fewer than two values are given.
    """
    changes = daily_changes(counts)
    gained = sum(change for change in changes if change > 0)
    lost = -sum(change for change in changes if change < 0)
    if lost == 0:
        return None
    return round(gained / lost, 2)


def longest_record_drought(counts: Sequence[float]) -> int:
    """Return the longest run of consecutive days without a new all-time high.

    Complements :func:`new_high_days`: where that lists the record-setting
    days, this measures the worst stretch between them (including any
    trailing stretch since the last record). The first day sets the initial
    high, so ``[100, 120, 115, 110, 130, 125]`` gives ``2`` (days 2-3).
    A series that sets a record every day gives ``0``.

    Raises:
        ValueError: if ``counts`` is empty.
    """
    if not counts:
        raise ValueError("counts must not be empty")
    longest = current = 0
    best = counts[0]
    for value in counts[1:]:
        if value > best:
            best = value
            current = 0
        else:
            current += 1
            longest = max(longest, current)
    return longest


def average_up_day_gain(counts: Sequence[float]) -> Optional[float]:
    """Return the mean gain across only the days that grew.

    Where :func:`average_daily_growth` blends good and bad days together,
    this shows how big a typical growing day is, which pairs well with
    :func:`positive_day_share`. ``[100, 130, 120, 150, 150]`` grows by 30
    on two days, giving ``30.0``. Returns ``None`` when no day grew.
    Rounded to two decimals.

    Raises:
        ValueError: if fewer than two values are given.
    """
    gains = [change for change in daily_changes(counts) if change > 0]
    if not gains:
        return None
    return round(statistics.mean(gains), 2)


def average_down_day_loss(counts: Sequence[float]) -> Optional[float]:
    """Return the mean size of the drops on days that shrank, as a positive number.

    The mirror of :func:`average_up_day_gain`: comparing the two shows
    whether losing days are small blips or real setbacks.
    ``[100, 130, 120, 150, 140, 140]`` falls by 10 twice, giving ``10.0``.
    Returns ``None`` when no day shrank. Rounded to two decimals.

    Raises:
        ValueError: if fewer than two values are given.
    """
    losses = [-change for change in daily_changes(counts) if change < 0]
    if not losses:
        return None
    return round(statistics.mean(losses), 2)


def new_high_rate(counts: Sequence[float]) -> float:
    """Return the share of days (after the first) that set a new all-time high.

    Builds on :func:`new_high_days`: ``[100, 120, 115, 130, 130, 150]`` sets
    records on 3 of its 5 later days, giving ``0.6``. A rate near 1.0 means
    the channel breaks its record almost every day; ``0.0`` means it never
    beat its first value. Rounded to four decimals.

    Raises:
        ValueError: if fewer than two values are given.
    """
    if len(counts) < 2:
        raise ValueError("need at least two daily values")
    return round(len(new_high_days(counts)) / (len(counts) - 1), 4)


def underwater_day_share(counts: Sequence[float]) -> float:
    """Return the percentage of days (after the first) spent below the running peak.

    Complements :func:`max_drawdown_percent` and :func:`longest_drawdown_days`
    by measuring *how often* the channel was recovering rather than how deep
    or long the worst slump was. ``[100, 120, 110, 115, 130]`` sits below its
    120 peak on two of four later days, giving ``50.0``. A steadily growing
    channel scores ``0.0``. Rounded to two decimals.

    Raises:
        ValueError: if fewer than two values are given.
    """
    if len(counts) < 2:
        raise ValueError("need at least two daily values")
    peak = counts[0]
    below = 0
    for value in counts[1:]:
        if value < peak:
            below += 1
        else:
            peak = value
    return round(below / (len(counts) - 1) * 100, 2)


def median_up_day_gain(counts: Sequence[float]) -> Optional[float]:
    """Return the median gain across only the days that grew.

    A spike-resistant companion to :func:`average_up_day_gain`: one viral day
    can drag the mean far above what a normal growing day looks like, while
    the median stays put. ``[100, 105, 111, 211, 216]`` grows by
    ``[5, 6, 100, 5]``, so the mean is ``29.0`` but the median is ``5.5``.
    Returns ``None`` when no day grew. Rounded to two decimals.

    Raises:
        ValueError: if fewer than two values are given.
    """
    gains = [change for change in daily_changes(counts) if change > 0]
    if not gains:
        return None
    return round(statistics.median(gains), 2)


def median_down_day_loss(counts: Sequence[float]) -> Optional[float]:
    """Return the median size of the drops on days that shrank, as a positive number.

    The spike-resistant mirror of :func:`average_down_day_loss`, pairing with
    :func:`median_up_day_gain`: one mass-unsubscribe day can inflate the mean
    loss while the median still reflects a normal losing day.
    ``[100, 98, 96, 46, 44]`` falls by ``[2, 2, 50, 2]``, so the mean is
    ``14.0`` but the median is ``2.0``. Returns ``None`` when no day shrank.
    Rounded to two decimals.

    Raises:
        ValueError: if fewer than two values are given.
    """
    losses = [-change for change in daily_changes(counts) if change < 0]
    if not losses:
        return None
    return round(statistics.median(losses), 2)
