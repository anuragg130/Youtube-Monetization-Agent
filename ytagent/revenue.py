"""Estimate ad revenue from view counts and RPM (revenue per mille)."""
import math
import statistics
from decimal import ROUND_HALF_UP, Decimal
from typing import Dict, List, Mapping, Optional, Sequence, Tuple


def estimate_revenue(monetized_views: int, rpm: float) -> float:
    """Return estimated creator revenue for ``monetized_views`` at ``rpm``.

    RPM is the revenue earned per 1,000 views after YouTube's share.

    Raises:
        ValueError: if views or RPM is negative.
    """
    if monetized_views < 0 or rpm < 0:
        raise ValueError("views and rpm must be non-negative")
    return round(monetized_views / 1000 * rpm, 2)


def rpm_needed_for_target(target_revenue: float, monetized_views: int) -> float:
    """Return the RPM required to earn ``target_revenue`` from ``monetized_views``.

    The inverse of :func:`estimate_revenue` for a fixed view count: earning
    $250 from 50,000 monetized views needs an RPM of ``5.0``. Compare the
    result with your channel's :func:`effective_rpm` to see whether a revenue
    goal is realistic without more views.

    Raises:
        ValueError: if the target is negative or views are not positive.
    """
    if target_revenue < 0:
        raise ValueError("target_revenue must be non-negative")
    if monetized_views <= 0:
        raise ValueError("monetized_views must be positive")
    return round(target_revenue / monetized_views * 1000, 2)


def effective_rpm(revenue: float, views: int) -> float:
    """Return the observed RPM given total ``revenue`` over ``views``.

    Returns 0.0 when there are no views.
    """
    if revenue < 0 or views < 0:
        raise ValueError("revenue and views must be non-negative")
    if views == 0:
        return 0.0
    return round(revenue / views * 1000, 2)


def revenue_range(monetized_views: int, low_rpm: float, high_rpm: float) -> Dict[str, float]:
    """Return low/high revenue estimates for an uncertain RPM band."""
    if low_rpm > high_rpm:
        raise ValueError("low_rpm must not exceed high_rpm")
    return {
        "low": estimate_revenue(monetized_views, low_rpm),
        "high": estimate_revenue(monetized_views, high_rpm),
    }


def views_needed_for_revenue(target_revenue: float, rpm: float) -> int:
    """Return the monetized views needed to earn ``target_revenue`` at ``rpm``.

    The inverse of :func:`estimate_revenue`, rounded up to whole views. For
    example, earning $500 at a $2.50 RPM needs 200,000 monetized views.

    Raises:
        ValueError: if the target is negative or ``rpm`` is not positive.
    """
    if target_revenue < 0:
        raise ValueError("target_revenue must be non-negative")
    if rpm <= 0:
        raise ValueError("rpm must be positive")
    return math.ceil(round(target_revenue / rpm * 1000, 6))


def project_monthly_revenue(daily_views: float, rpm: float, monetized_share: float = 1.0, days: int = 30) -> float:
    """Project revenue over ``days`` from an average daily view count.

    ``monetized_share`` is the fraction of views that carry ads (0-1), since
    not every playback is monetized. For example 2,000 daily views at a $3 RPM
    with 60% monetized views gives ``108.0`` over 30 days.

    Raises:
        ValueError: if inputs are negative, ``days`` < 1, or the share exceeds 1.
    """
    if daily_views < 0:
        raise ValueError("daily_views must be non-negative")
    if not 0 <= monetized_share <= 1:
        raise ValueError("monetized_share must be between 0 and 1")
    if days < 1:
        raise ValueError("days must be at least 1")
    return estimate_revenue(round(daily_views * monetized_share * days), rpm)


def rpm_from_cpm(cpm: float, creator_share: float = 0.55, monetized_share: float = 1.0) -> float:
    """Estimate RPM from an advertiser CPM.

    CPM is what advertisers pay per 1,000 ad impressions; RPM is what the
    creator earns per 1,000 views. YouTube's standard long-form split gives
    creators 55% of ad revenue, and only ``monetized_share`` of views show
    ads. For example a $10 CPM with 60% monetized views gives an RPM of 3.3.

    Raises:
        ValueError: if ``cpm`` is negative or a share is outside ``[0, 1]``.
    """
    if cpm < 0:
        raise ValueError("cpm must be non-negative")
    if not 0 <= creator_share <= 1 or not 0 <= monetized_share <= 1:
        raise ValueError("shares must be between 0 and 1")
    return round(cpm * creator_share * monetized_share, 2)


def break_even_daily_views(monthly_costs: float, rpm: float, monetized_share: float = 1.0, days: int = 30) -> int:
    """Return the average daily views needed to cover ``monthly_costs``.

    The inverse of :func:`project_monthly_revenue`: useful for checking
    whether editing, gear or software spend is covered by ad revenue. For
    example $300 of monthly costs at a $3 RPM with 50% monetized views needs
    6,667 views a day over 30 days.

    Raises:
        ValueError: if costs are negative, ``rpm`` is not positive,
            ``monetized_share`` is not in ``(0, 1]`` or ``days`` < 1.
    """
    if not 0 < monetized_share <= 1:
        raise ValueError("monetized_share must be greater than 0 and at most 1")
    if days < 1:
        raise ValueError("days must be at least 1")
    monetized_needed = views_needed_for_revenue(monthly_costs, rpm)
    return math.ceil(round(monetized_needed / monetized_share / days, 6))


def revenue_per_subscriber(revenue: float, subscribers: int) -> float:
    """Return average ``revenue`` earned per subscriber, rounded to cents.

    A rough measure of how valuable each subscriber is, useful when weighing
    a subscriber milestone against :func:`estimate_revenue`. Returns 0.0
    when the channel has no subscribers.

    Raises:
        ValueError: if revenue or subscribers is negative.
    """
    if revenue < 0 or subscribers < 0:
        raise ValueError("revenue and subscribers must be non-negative")
    if subscribers == 0:
        return 0.0
    return round(revenue / subscribers, 2)


def revenue_change_percent(previous: float, current: float) -> float:
    """Return the percentage change in revenue between two periods.

    ``revenue_change_percent(200, 250)`` gives ``25.0``; a drop gives a
    negative value. Useful for month-over-month earnings reports alongside
    :func:`project_monthly_revenue`.

    Raises:
        ValueError: if ``previous`` is not positive or ``current`` is negative.
    """
    if previous <= 0:
        raise ValueError("previous revenue must be positive")
    if current < 0:
        raise ValueError("current revenue must be non-negative")
    return round((current - previous) / previous * 100, 2)


def revenue_share_by_source(revenues: Mapping[str, float]) -> Dict[str, float]:
    """Return each revenue source's share of the total as a percentage.

    ``revenues`` maps a source name (e.g. ``"ads"``, ``"memberships"``,
    ``"super_chat"``) to its earnings. Shares are rounded to two decimals and
    returned largest first. An all-zero total gives 0.0 for every source.

    Raises:
        ValueError: if ``revenues`` is empty or any amount is negative.
    """
    if not revenues:
        raise ValueError("revenues must not be empty")
    if any(amount < 0 for amount in revenues.values()):
        raise ValueError("revenue amounts must be non-negative")
    total = sum(revenues.values())
    shares = {
        source: round(amount / total * 100, 2) if total else 0.0
        for source, amount in revenues.items()
    }
    return dict(sorted(shares.items(), key=lambda item: (-item[1], item[0])))


def revenue_diversification(revenues: Mapping[str, float]) -> float:
    """Return how evenly earnings are spread across revenue sources, from 0 to 1.

    Computed as ``1 - HHI`` where HHI is the Herfindahl-Hirschman index (the
    sum of squared shares) of the amounts in ``revenues``. A channel living
    entirely on ads scores ``0.0``; two equal sources score ``0.5`` and four
    equal sources ``0.75``. Pairs with :func:`revenue_share_by_source`. An
    all-zero total gives 0.0. Rounded to four decimals.

    Raises:
        ValueError: if ``revenues`` is empty or any amount is negative.
    """
    if not revenues:
        raise ValueError("revenues must not be empty")
    if any(amount < 0 for amount in revenues.values()):
        raise ValueError("revenue amounts must be non-negative")
    total = sum(revenues.values())
    if total == 0:
        return 0.0
    hhi = sum((amount / total) ** 2 for amount in revenues.values())
    return round(1 - hhi, 4)


def revenue_per_watch_hour(revenue: float, watch_hours: float) -> float:
    """Return earnings per hour of watch time, rounded to cents.

    Long videos can have a modest RPM yet earn well per hour watched, so
    this complements :func:`effective_rpm` when comparing formats. For
    example $90 over 1,200 watch hours gives ``0.08``. Returns 0.0 when
    there is no watch time.

    Raises:
        ValueError: if revenue or watch hours is negative.
    """
    if revenue < 0 or watch_hours < 0:
        raise ValueError("revenue and watch_hours must be non-negative")
    if watch_hours == 0:
        return 0.0
    rate = Decimal(str(revenue)) / Decimal(str(watch_hours))
    return float(rate.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def annualized_revenue(revenue: float, days: int) -> float:
    """Scale earnings from a ``days``-long period up to a 365-day estimate.

    Lets reports covering different window lengths be compared on the same
    footing: $250 earned over 30 days annualizes to ``3041.67``.

    Raises:
        ValueError: if ``revenue`` is negative or ``days`` < 1.
    """
    if revenue < 0:
        raise ValueError("revenue must be non-negative")
    if days < 1:
        raise ValueError("days must be at least 1")
    return round(revenue / days * 365, 2)


def daily_revenue_needed(target_revenue: float, earned_so_far: float, days_remaining: int) -> float:
    """Return the average daily revenue required to hit ``target_revenue``.

    Useful mid-month: with a $500 goal, $320 already earned and 9 days left,
    the channel needs ``20.0`` per day. Returns ``0.0`` once the target has
    already been reached.

    Raises:
        ValueError: if any amount is negative or ``days_remaining`` < 1.
    """
    if target_revenue < 0 or earned_so_far < 0:
        raise ValueError("revenue amounts must be non-negative")
    if days_remaining < 1:
        raise ValueError("days_remaining must be at least 1")
    shortfall = max(target_revenue - earned_so_far, 0.0)
    return round(shortfall / days_remaining, 2)


def cumulative_revenue(daily_revenues: Sequence[float]) -> List[float]:
    """Return the running total of ``daily_revenues``.

    Handy for plotting month-to-date earnings: ``[10, 12.5, 7.25]`` gives
    ``[10.0, 22.5, 29.75]``. An empty sequence yields an empty list.

    Raises:
        ValueError: if any daily amount is negative.
    """
    totals: List[float] = []
    running = 0.0
    for amount in daily_revenues:
        if amount < 0:
            raise ValueError("daily revenues must be non-negative")
        running += amount
        totals.append(round(running, 2))
    return totals


def payout_day(daily_revenues: Sequence[float], threshold: float = 100.0) -> Optional[int]:
    """Return the 0-based day on which earnings first reach ``threshold``.

    AdSense only pays out once the balance hits a minimum (US$100 by
    default), so this tells a new channel which day of an export crossed
    it. Built on :func:`cumulative_revenue`: ``[40, 35, 30]`` reaches 100
    on day ``2``. Returns ``None`` if the threshold is never reached.

    Raises:
        ValueError: if ``threshold`` is not positive or any amount is negative.
    """
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    for day, total in enumerate(cumulative_revenue(daily_revenues)):
        if total >= threshold:
            return day
    return None


def rpm_by_video(videos: Sequence[Mapping[str, float]]) -> Dict[str, float]:
    """Return each video's observed RPM plus the view-weighted channel RPM.

    Each mapping needs ``title``, ``revenue`` and ``views`` keys. Per-video
    values come from :func:`effective_rpm`; the extra ``"__overall__"`` entry
    divides total revenue by total views, so heavily viewed videos count
    more than a simple average of the per-video RPMs would.

    Raises:
        ValueError: if ``videos`` is empty, a key is missing, a title repeats,
            or any revenue or view count is negative.
    """
    if not videos:
        raise ValueError("videos must not be empty")
    rpms: Dict[str, float] = {}
    total_revenue = 0.0
    total_views = 0
    for video in videos:
        try:
            title, revenue, views = video["title"], video["revenue"], int(video["views"])
        except KeyError as exc:
            raise ValueError(f"video is missing {exc.args[0]!r}") from None
        if title in rpms:
            raise ValueError(f"duplicate video title {title!r}")
        rpms[str(title)] = effective_rpm(revenue, views)
        total_revenue += revenue
        total_views += views
    rpms["__overall__"] = effective_rpm(total_revenue, total_views)
    return rpms


def projected_period_revenue(earned_so_far: float, days_elapsed: int, days_in_period: int = 30) -> float:
    """Extrapolate end-of-period revenue from the pace so far.

    Assumes the remaining days earn at the same average rate as the elapsed
    ones: $320 after 21 of 30 days projects ``457.14``. Compare the result
    with a goal, or use :func:`daily_revenue_needed` to see the required pace.

    Raises:
        ValueError: if ``earned_so_far`` is negative, ``days_elapsed`` < 1,
            or ``days_elapsed`` exceeds ``days_in_period``.
    """
    if earned_so_far < 0:
        raise ValueError("earned_so_far must be non-negative")
    if days_elapsed < 1:
        raise ValueError("days_elapsed must be at least 1")
    if days_elapsed > days_in_period:
        raise ValueError("days_elapsed cannot exceed days_in_period")
    return round(earned_so_far / days_elapsed * days_in_period, 2)


def best_revenue_day(daily_revenues: Sequence[float]) -> Tuple[int, float]:
    """Return the 0-based index and amount of the highest-earning day.

    Ties go to the earliest day, so ``[12.0, 30.5, 30.5]`` gives
    ``(1, 30.5)``. Pair it with :func:`cumulative_revenue` to see how much a
    single viral day contributed to the period total.

    Raises:
        ValueError: if ``daily_revenues`` is empty or any amount is negative.
    """
    if not daily_revenues:
        raise ValueError("daily_revenues must not be empty")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    best = max(range(len(daily_revenues)), key=lambda day: (daily_revenues[day], -day))
    return best, float(daily_revenues[best])


def worst_revenue_day(daily_revenues: Sequence[float]) -> Tuple[int, float]:
    """Return the 0-based index and amount of the lowest-earning day.

    The counterpart to :func:`best_revenue_day`; ties go to the earliest day,
    so ``[5.0, 1.5, 1.5]`` gives ``(1, 1.5)``.

    Raises:
        ValueError: if ``daily_revenues`` is empty or any amount is negative.
    """
    if not daily_revenues:
        raise ValueError("daily_revenues must not be empty")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    worst = min(range(len(daily_revenues)), key=lambda day: (daily_revenues[day], day))
    return worst, float(daily_revenues[worst])


def top_days_revenue_share(daily_revenues: Sequence[float], n: int = 3) -> float:
    """Return the percentage of total revenue earned on the ``n`` best days.

    A high share means earnings hinge on a few spikes rather than steady
    income: ``[10.0, 10.0, 80.0]`` with ``n=1`` gives ``80.0``. Returns 0.0
    when total revenue is zero. ``n`` larger than the number of days simply
    covers every day.

    Raises:
        ValueError: if ``n`` is below 1 or any amount is negative.
    """
    if n < 1:
        raise ValueError("n must be at least 1")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    total = sum(daily_revenues)
    if total == 0:
        return 0.0
    top = sum(sorted(daily_revenues, reverse=True)[:n])
    return round(top / total * 100, 2)


def longest_earning_streak(daily_revenues: Sequence[float], threshold: float = 0.01) -> int:
    """Return the longest run of consecutive days earning at least ``threshold``.

    Measures how consistently a channel earns rather than how much: with the
    default one-cent threshold, ``[3.0, 0.0, 2.0, 4.5, 1.0]`` gives ``3``.
    Raise ``threshold`` to ask, for example, how many days in a row the
    channel cleared $10. An empty sequence gives ``0``.

    Raises:
        ValueError: if ``threshold`` is negative or any amount is negative.
    """
    if threshold < 0:
        raise ValueError("threshold must be non-negative")
    longest = current = 0
    for amount in daily_revenues:
        if amount < 0:
            raise ValueError("daily revenues must be non-negative")
        current = current + 1 if amount >= threshold else 0
        longest = max(longest, current)
    return longest


def trailing_revenue_totals(daily_revenues: Sequence[float], window: int = 28) -> List[float]:
    """Return the revenue earned over each trailing ``window``-day period.

    Mirrors the "last 28 days" figure YouTube Studio reports, but for every
    day in the series, so you can see how that headline number moved over
    time. The result has one value per full window, in day order:
    ``[1.0, 2.0, 3.0, 4.0]`` with ``window=2`` gives ``[3.0, 5.0, 7.0]``.
    A series shorter than ``window`` gives an empty list.

    Raises:
        ValueError: if ``window`` is below 1 or any amount is negative.
    """
    if window < 1:
        raise ValueError("window must be at least 1")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    values = [float(amount) for amount in daily_revenues]
    if len(values) < window:
        return []
    totals = [sum(values[:window])]
    for day in range(window, len(values)):
        totals.append(totals[-1] + values[day] - values[day - window])
    return [round(total, 2) for total in totals]


def revenue_volatility(daily_revenues: Sequence[float]) -> float:
    """Return the coefficient of variation of daily revenue, as a percentage.

    Divides the sample standard deviation by the mean so channels of any size
    can be compared: ``10.0`` means a typical day lands within about 10% of
    the average, while values above ``100.0`` signal income dominated by a few
    spikes. Fewer than two days, or a series with no revenue at all, gives
    ``0.0``.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    values = [float(amount) for amount in daily_revenues]
    if len(values) < 2:
        return 0.0
    mean = statistics.mean(values)
    if mean == 0:
        return 0.0
    return round(statistics.stdev(values) / mean * 100, 2)


def median_daily_revenue(daily_revenues: Sequence[float], skip_zero_days: bool = False) -> float:
    """Return the median revenue per day, rounded to cents.

    The median describes a typical day better than the mean when one viral
    video or a sponsorship payout inflates a few days: ``[1.0, 1.5, 2.0,
    40.0]`` gives ``1.75`` where the mean is ``11.12``. Set
    ``skip_zero_days`` to ignore days with no earnings, e.g. before
    monetization was switched on. An empty series (after skipping) gives
    ``0.0``.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    values = [float(amount) for amount in daily_revenues if not (skip_zero_days and amount == 0)]
    if not values:
        return 0.0
    return round(statistics.median(values), 2)


def earning_day_share(daily_revenues: Sequence[float]) -> float:
    """Return the percentage of days that earned any revenue.

    A channel that only earns on upload days shows a low share even when its
    totals look healthy, which flags lumpy income: ``[0.0, 2.0, 0.0, 3.0]``
    gives ``50.0``. An empty series gives ``0.0``.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    if not daily_revenues:
        return 0.0
    earning = sum(1 for amount in daily_revenues if amount > 0)
    return round(earning / len(daily_revenues) * 100, 1)


def days_meeting_revenue_share(daily_revenues: Sequence[float], threshold: float) -> float:
    """Return the percentage of days that earned at least ``threshold``.

    Where :func:`earning_day_share` only asks whether a day earned anything,
    this checks days against a meaningful bar such as a daily income goal:
    ``[0.0, 4.0, 6.0, 10.0]`` with a threshold of ``5.0`` gives ``50.0``. An
    empty series gives ``0.0``.

    Raises:
        ValueError: if ``threshold`` or any amount is negative.
    """
    if threshold < 0:
        raise ValueError("threshold must be non-negative")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    if not daily_revenues:
        return 0.0
    meeting = sum(1 for amount in daily_revenues if amount >= threshold)
    return round(meeting / len(daily_revenues) * 100, 1)


def days_for_revenue_share(daily_revenues: Sequence[float], share: float = 50.0) -> int:
    """Return the fewest days that together earned ``share`` percent of revenue.

    A small answer means income is concentrated in a handful of viral days:
    ``[1.0, 1.0, 8.0]`` reaches 50% with just ``1`` day. A series with no
    revenue at all gives ``0``.

    Raises:
        ValueError: if any amount is negative or ``share`` is not in (0, 100].
    """
    if not 0 < share <= 100:
        raise ValueError("share must be between 0 (exclusive) and 100")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    total = sum(daily_revenues)
    if total == 0:
        return 0
    needed = total * share / 100
    running = 0.0
    for count, amount in enumerate(sorted(daily_revenues, reverse=True), start=1):
        running += amount
        if running >= needed - 1e-9:
            return count
    return len(daily_revenues)


def revenue_gini(revenues: Sequence[float]) -> float:
    """Return the Gini coefficient of revenue across days or videos.

    ``0.0`` means income is spread perfectly evenly; values near ``1.0``
    mean almost everything came from a single day or video. Where
    :func:`days_for_revenue_share` counts days, this gives one comparable
    score. Rounded to three decimals; an empty or all-zero series gives 0.0.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in revenues):
        raise ValueError("revenues must be non-negative")
    total = sum(revenues)
    if not revenues or total == 0:
        return 0.0
    ordered = sorted(revenues)
    n = len(ordered)
    weighted = sum(rank * amount for rank, amount in enumerate(ordered, start=1))
    return round((2 * weighted) / (n * total) - (n + 1) / n, 3)


def period_over_period_revenue_change(daily_revenues: Sequence[float], window: int = 28) -> float:
    """Return the percentage change between the last two ``window``-day periods.

    Compares the revenue of the most recent ``window`` days with the
    ``window`` days before it, matching YouTube Studio's "vs previous 28
    days" comparison. ``[1, 1, 2, 2]`` with ``window=2`` gives ``100.0``.
    Built on :func:`trailing_revenue_totals` and :func:`revenue_change_percent`.

    Raises:
        ValueError: if there are fewer than ``2 * window`` days, any amount is
            negative, or the earlier period earned nothing.
    """
    if window < 1:
        raise ValueError("window must be at least 1")
    if len(daily_revenues) < 2 * window:
        raise ValueError(f"need at least {2 * window} days of revenue")
    totals = trailing_revenue_totals(daily_revenues, window)
    return revenue_change_percent(totals[-1 - window], totals[-1])


def max_revenue_drawdown(daily_revenues: Sequence[float], window: int = 7) -> float:
    """Return the largest peak-to-trough drop in rolling revenue, as a percentage.

    Rolling ``window``-day totals from :func:`trailing_revenue_totals` smooth
    out single slow days, then the deepest fall from any earlier peak is
    reported. ``[5, 5, 1, 1, 4, 4]`` with ``window=2`` peaks at 10.0, bottoms
    at 2.0 and gives ``80.0``. A series that never declines, or has fewer than
    ``window`` days, gives ``0.0``.

    Raises:
        ValueError: if ``window`` is below 1 or any amount is negative.
    """
    if window < 1:
        raise ValueError("window must be at least 1")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    if len(daily_revenues) < window:
        return 0.0
    peak = 0.0
    worst = 0.0
    for total in trailing_revenue_totals(daily_revenues, window):
        peak = max(peak, total)
        if peak > 0:
            worst = max(worst, (peak - total) / peak * 100)
    return round(worst, 2)


def average_earning_day_revenue(daily_revenues: Sequence[float]) -> float:
    """Return the mean revenue on days that earned anything.

    Complements :func:`earning_day_share`: a channel earning only on upload
    days can have a low overall daily average while each earning day is
    strong. ``[0.0, 4.0, 0.0, 6.0]`` gives ``5.0``. A series with no earning
    days gives ``0.0``.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    earning = [float(amount) for amount in daily_revenues if amount > 0]
    if not earning:
        return 0.0
    return round(sum(earning) / len(earning), 2)


def median_earning_day_revenue(daily_revenues: Sequence[float]) -> float:
    """Return the median revenue on days that earned anything.

    A robust companion to :func:`average_earning_day_revenue`: one viral day
    can drag the mean of earning days far above what a typical earning day
    brings in, while the median stays put. ``[0.0, 2.0, 3.0, 40.0]`` gives
    ``3.0``. A series with no earning days gives ``0.0``.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    earning = [float(amount) for amount in daily_revenues if amount > 0]
    if not earning:
        return 0.0
    return round(statistics.median(earning), 2)


def longest_dry_streak(daily_revenues: Sequence[float]) -> int:
    """Return the longest run of consecutive days that earned nothing.

    The counterpart of :func:`longest_earning_streak`: a long dry spell
    usually means uploads paused or a video lost its monetization.
    ``[3.0, 0.0, 0.0, 2.0, 0.0]`` gives ``2``. An empty series gives ``0``.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    longest = current = 0
    for amount in daily_revenues:
        current = current + 1 if amount == 0 else 0
        longest = max(longest, current)
    return longest


def dry_day_indices(daily_revenues: Sequence[float]) -> List[int]:
    """Return the zero-based positions of days that earned nothing.

    Pairs with :func:`longest_dry_streak` and :func:`earning_day_share` by
    pointing at *which* days were dry, so they can be matched against upload
    gaps or demonetization notices. ``[3.0, 0.0, 2.0, 0.0]`` gives ``[1, 3]``.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    return [index for index, amount in enumerate(daily_revenues) if amount == 0]


def days_since_last_earning(daily_revenues: Sequence[float]) -> Optional[int]:
    """Return how many days have passed since the channel last earned revenue.

    Counts back from the final day of the series to the most recent day with
    revenue above zero, so ``0`` means the latest day earned something.
    ``[3.0, 0.0, 0.0]`` gives ``2`` and ``[0.0, 4.0]`` gives ``0``. Returns
    ``None`` when no day in the series earned anything (including an empty
    series). Useful alongside :func:`dry_day_indices` to spot a dry spell
    that is still ongoing.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    for offset, amount in enumerate(reversed(daily_revenues)):
        if amount > 0:
            return offset
    return None


def earning_streaks(daily_revenues: Sequence[float], threshold: float = 0.01) -> List[int]:
    """Return the length of every run of consecutive days earning ``threshold`` or more.

    Where :func:`longest_earning_streak` keeps only the best run, this lists
    each one in order so their typical length can be inspected:
    ``[3.0, 0.0, 2.0, 4.5, 0.0, 1.0]`` gives ``[1, 2, 1]``. A series with no
    earning days (or an empty series) gives ``[]``.

    Raises:
        ValueError: if ``threshold`` is negative or any amount is negative.
    """
    if threshold < 0:
        raise ValueError("threshold must be non-negative")
    streaks: List[int] = []
    current = 0
    for amount in daily_revenues:
        if amount < 0:
            raise ValueError("daily revenues must be non-negative")
        if amount >= threshold:
            current += 1
        elif current:
            streaks.append(current)
            current = 0
    if current:
        streaks.append(current)
    return streaks


def top_revenue_day_indices(daily_revenues: Sequence[float], n: int = 3) -> List[int]:
    """Return the positions of the ``n`` highest-earning days, best first.

    Complements :func:`top_days_revenue_share`, which says *how much* the
    spikes contribute, by saying *which* days they were so they can be
    matched to uploads. Ties keep the earlier day first, days earning
    nothing are never included, and ``n`` larger than the number of
    earning days returns them all: ``[5.0, 0.0, 9.0, 5.0]`` with ``n=2``
    gives ``[2, 0]``.

    Raises:
        ValueError: if ``n`` is below 1 or any amount is negative.
    """
    if n < 1:
        raise ValueError("n must be at least 1")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    earning = [index for index, amount in enumerate(daily_revenues) if amount > 0]
    ranked = sorted(earning, key=lambda index: (-daily_revenues[index], index))
    return ranked[:n]


def bottom_revenue_day_indices(daily_revenues: Sequence[float], n: int = 3) -> List[int]:
    """Return the positions of the ``n`` lowest-earning days, weakest first.

    The counterpart of :func:`top_revenue_day_indices`. Only days that
    earned something are ranked (see :func:`dry_day_indices` for days that
    earned nothing), ties keep the earlier day first, and ``n`` larger than
    the number of earning days returns them all: ``[5.0, 0.0, 9.0, 2.0]``
    with ``n=2`` gives ``[3, 0]``.

    Raises:
        ValueError: if ``n`` is below 1 or any amount is negative.
    """
    if n < 1:
        raise ValueError("n must be at least 1")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    earning = [index for index, amount in enumerate(daily_revenues) if amount > 0]
    ranked = sorted(earning, key=lambda index: (daily_revenues[index], index))
    return ranked[:n]


def revenue_trend_slope(daily_revenues: Sequence[float]) -> float:
    """Return the least-squares trend of daily revenue in dollars per day.

    Fits a straight line through ``(day_index, revenue)`` pairs, so a single
    spike moves the result far less than comparing the first and last day.
    A positive slope means earnings are trending up: ``[1.0, 2.0, 2.0,
    4.0]`` gives ``0.9``. Rounded to cents; fewer than two days gives
    ``0.0``.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    values = [float(amount) for amount in daily_revenues]
    if len(values) < 2:
        return 0.0
    slope, _ = statistics.linear_regression(range(len(values)), values)
    return round(slope, 2)


def revenue_run_rate(daily_revenues: Sequence[float], window: int = 7, days: int = 30) -> float:
    """Return the revenue expected over ``days`` if the last ``window`` days' pace holds.

    Unlike :func:`projected_period_revenue`, which averages everything earned
    so far, this only looks at the most recent ``window`` days, so it reacts
    quickly to a new hit video or an RPM drop: ``[1, 1, 1, 4, 4]`` with
    ``window=2`` gives ``120.0`` for a 30-day period.

    Raises:
        ValueError: if ``window`` or ``days`` is not positive, ``window``
            exceeds the number of days given, or any amount is negative.
    """
    if window < 1:
        raise ValueError("window must be at least 1")
    if days < 1:
        raise ValueError("days must be at least 1")
    if window > len(daily_revenues):
        raise ValueError("window must not exceed the number of days")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    recent = daily_revenues[-window:]
    return round(sum(recent) / window * days, 2)


def week_over_week_revenue_changes(daily_revenues: Sequence[float], week_length: int = 7) -> List[Optional[float]]:
    """Return the percentage change in revenue between consecutive full weeks.

    Daily revenues are grouped into weeks of ``week_length`` days; a trailing
    partial week is ignored so it doesn't look like a sudden drop. Each value
    compares a week with the one before it, so ``n`` full weeks give ``n - 1``
    changes. A change after a week that earned nothing is ``None`` because
    it can't be expressed as a percentage: 14 days earning ``1.0`` then
    ``1.5`` per day gives ``[50.0]``.

    Raises:
        ValueError: if ``week_length`` is below 1 or any amount is negative.
    """
    if week_length < 1:
        raise ValueError("week_length must be at least 1")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    full_weeks = len(daily_revenues) // week_length
    totals = [
        sum(daily_revenues[i * week_length : (i + 1) * week_length]) for i in range(full_weeks)
    ]
    changes: List[Optional[float]] = []
    for previous, current in zip(totals, totals[1:]):
        changes.append(None if previous == 0 else round((current - previous) / previous * 100, 2))
    return changes


def revenue_target_pace(
    earned_so_far: float, days_elapsed: int, target_revenue: float, days_in_period: int = 30
) -> Dict[str, object]:
    """Check whether the current earning pace will reach ``target_revenue``.

    Combines :func:`projected_period_revenue` and :func:`daily_revenue_needed`
    into one status dict: ``projected`` end-of-period revenue, the ``gap``
    between projection and target (negative means a shortfall), the current
    ``daily_pace``, the ``required_daily`` rate for the remaining days and an
    ``on_track`` flag. $320 after 21 of 30 days against a $500 target gives a
    projection of ``457.14`` and a gap of ``-42.86``.

    Raises:
        ValueError: if ``target_revenue`` is negative, or the inputs are
            rejected by :func:`projected_period_revenue`.
    """
    if target_revenue < 0:
        raise ValueError("target_revenue must be non-negative")
    projected = projected_period_revenue(earned_so_far, days_elapsed, days_in_period)
    days_remaining = days_in_period - days_elapsed
    remaining = max(target_revenue - earned_so_far, 0.0)
    required = round(remaining / days_remaining, 2) if days_remaining else (0.0 if remaining == 0 else math.inf)
    return {
        "projected": projected,
        "gap": round(projected - target_revenue, 2),
        "daily_pace": round(earned_so_far / days_elapsed, 2),
        "required_daily": required,
        "on_track": projected >= target_revenue,
    }


def dry_streaks(daily_revenues: Sequence[float]) -> List[int]:
    """Return the length of every run of consecutive days that earned nothing.

    The counterpart of :func:`earning_streaks`, and a fuller view than
    :func:`longest_dry_streak`: many short gaps point to irregular uploads,
    while one long gap suggests a pause or lost monetization.
    ``[3.0, 0.0, 0.0, 2.0, 0.0]`` gives ``[2, 1]``. A series with no dry days
    (or an empty series) gives ``[]``.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    streaks: List[int] = []
    current = 0
    for amount in daily_revenues:
        if amount == 0:
            current += 1
        elif current:
            streaks.append(current)
            current = 0
    if current:
        streaks.append(current)
    return streaks


def average_dry_streak(daily_revenues: Sequence[float]) -> float:
    """Return the mean length, in days, of the runs that earned nothing.

    Summarises :func:`dry_streaks` in one number: ``[3.0, 0.0, 0.0, 2.0, 0.0]``
    has dry runs of 2 and 1 days, so the average is ``1.5``. Pair it with
    :func:`longest_dry_streak` to tell a single long pause apart from many
    short gaps. Returns 0.0 when there are no dry days.

    Raises:
        ValueError: if any amount is negative.
    """
    streaks = dry_streaks(daily_revenues)
    if not streaks:
        return 0.0
    return round(statistics.mean(streaks), 2)


def revenue_by_weekday(daily_revenues: Sequence[float], start_weekday: int = 0) -> Dict[str, float]:
    """Return total revenue earned on each day of the week.

    ``start_weekday`` is the weekday of the first entry (0 = Monday, as in
    :meth:`datetime.date.weekday`). Every weekday appears in the result, in
    Monday-to-Sunday order, even if it earned nothing, which makes it easy to
    spot that, say, weekend uploads monetize better. Totals are rounded to
    cents.

    Raises:
        ValueError: if ``start_weekday`` is outside 0-6 or any amount is negative.
    """
    if not 0 <= start_weekday <= 6:
        raise ValueError("start_weekday must be between 0 and 6")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    totals = [0.0] * 7
    for offset, amount in enumerate(daily_revenues):
        totals[(start_weekday + offset) % 7] += amount
    return {name: round(total, 2) for name, total in zip(names, totals)}


def best_revenue_weekday(daily_revenues: Sequence[float], start_weekday: int = 0) -> Tuple[str, float]:
    """Return ``(weekday, average_revenue)`` for the most lucrative day of the week.

    Builds on :func:`revenue_by_weekday` but compares averages rather than
    totals, so a weekday that simply appears one extra time in the series
    does not win by default. Weekdays that never occur are skipped, and ties
    keep the earlier weekday (Monday first). The average is rounded to cents.

    Raises:
        ValueError: if ``daily_revenues`` is empty, ``start_weekday`` is
            outside 0-6 or any amount is negative.
    """
    name, average = max(_weekday_averages(daily_revenues, start_weekday), key=lambda item: item[1])
    return name, round(average, 2)


def rank_revenue_weekdays(daily_revenues: Sequence[float], start_weekday: int = 0) -> List[Tuple[str, float]]:
    """Return every observed weekday ranked by average revenue, best first.

    Extends :func:`best_revenue_weekday` and :func:`worst_revenue_weekday`
    to the full week, which helps plan an upload schedule rather than just
    picking one day. Each entry is ``(weekday, average_revenue)`` rounded to
    cents; weekdays that never occur are skipped and ties keep Monday-first
    order.

    Raises:
        ValueError: if ``daily_revenues`` is empty, ``start_weekday`` is
            outside 0-6 or any amount is negative.
    """
    averages = _weekday_averages(daily_revenues, start_weekday)
    ranked = sorted(averages, key=lambda item: -item[1])
    return [(name, round(average, 2)) for name, average in ranked]


def worst_revenue_weekday(daily_revenues: Sequence[float], start_weekday: int = 0) -> Tuple[str, float]:
    """Return ``(weekday, average_revenue)`` for the least lucrative day of the week.

    The mirror of :func:`best_revenue_weekday`, useful for deciding which day
    to skip uploading or schedule a lighter video. Weekdays that never occur
    are skipped, ties keep the earlier weekday and the average is rounded to
    cents.

    Raises:
        ValueError: if ``daily_revenues`` is empty, ``start_weekday`` is
            outside 0-6 or any amount is negative.
    """
    name, average = min(_weekday_averages(daily_revenues, start_weekday), key=lambda item: item[1])
    return name, round(average, 2)


def revenue_weekday_spread(daily_revenues: Sequence[float], start_weekday: int = 0) -> float:
    """Return how much more the best weekday earns on average than the worst.

    The gap between :func:`best_revenue_weekday` and
    :func:`worst_revenue_weekday` in dollars per day: a small spread means
    upload timing barely matters, a large one suggests scheduling around the
    strong day. Returns 0.0 when only one weekday occurs. Rounded to cents.

    Raises:
        ValueError: if ``daily_revenues`` is empty, ``start_weekday`` is
            outside 0-6 or any amount is negative.
    """
    averages = [average for _, average in _weekday_averages(daily_revenues, start_weekday)]
    return round(max(averages) - min(averages), 2)


def median_revenue_by_weekday(daily_revenues: Sequence[float], start_weekday: int = 0) -> Dict[str, float]:
    """Return the median daily revenue for each day of the week.

    A robust counterpart to :func:`best_revenue_weekday`'s averages: one
    viral Friday can make every Friday look lucrative in the mean, while the
    median shows what a typical Friday earns. ``start_weekday`` is the
    weekday of the first entry (0 = Monday). Weekdays that never occur are
    left out; the rest appear Monday first, rounded to cents.

    Raises:
        ValueError: if ``daily_revenues`` is empty, ``start_weekday`` is
            outside 0-6 or any amount is negative.
    """
    if not daily_revenues:
        raise ValueError("daily_revenues must not be empty")
    if not 0 <= start_weekday <= 6:
        raise ValueError("start_weekday must be between 0 and 6")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    buckets: List[List[float]] = [[] for _ in range(7)]
    for offset, amount in enumerate(daily_revenues):
        buckets[(start_weekday + offset) % 7].append(amount)
    return {
        name: round(statistics.median(bucket), 2)
        for name, bucket in zip(names, buckets)
        if bucket
    }


def _weekday_averages(daily_revenues: Sequence[float], start_weekday: int) -> List[Tuple[str, float]]:
    """Return ``(weekday, average)`` for each weekday present, Monday first."""
    if not daily_revenues:
        raise ValueError("daily_revenues must not be empty")
    totals = revenue_by_weekday(daily_revenues, start_weekday)
    occurrences = [0] * 7
    for offset in range(len(daily_revenues)):
        occurrences[(start_weekday + offset) % 7] += 1
    return [(name, totals[name] / count) for name, count in zip(totals, occurrences) if count]


def revenue_percentile(daily_revenues: Sequence[float], percentile: float) -> float:
    """Return the given percentile of daily revenue (nearest-rank), rounded to cents.

    The revenue counterpart to :func:`ytagent.growth.daily_gain_percentile`:
    ``percentile=90`` shows what a strong earning day looks like, while
    ``percentile=10`` shows how little a slow day brings in. For example the
    75th percentile of ``[4.0, 1.5, 9.0, 3.0]`` is ``4.0``.

    Raises:
        ValueError: if no days are given, any amount is negative, or
            ``percentile`` is outside 0-100.
    """
    if not 0 <= percentile <= 100:
        raise ValueError("percentile must be between 0 and 100")
    if not daily_revenues:
        raise ValueError("need at least one daily revenue")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    ordered = sorted(float(amount) for amount in daily_revenues)
    rank = max(1, math.ceil(percentile / 100 * len(ordered)))
    return round(ordered[rank - 1], 2)


def weekend_revenue_share(daily_revenues: Sequence[float], start_weekday: int = 0) -> float:
    """Return the percentage of total revenue earned on Saturdays and Sundays.

    Builds on :func:`revenue_by_weekday`. A share well above 28.6% (two days
    out of seven) suggests the audience watches mostly at weekends, so
    uploads should land by Friday. Returns ``0.0`` when nothing was earned.
    The result is rounded to two decimal places.

    Raises:
        ValueError: if ``start_weekday`` is outside 0-6 or any amount is negative.
    """
    totals = revenue_by_weekday(daily_revenues, start_weekday)
    overall = sum(totals.values())
    if overall == 0:
        return 0.0
    return round((totals["Saturday"] + totals["Sunday"]) / overall * 100, 2)


def best_revenue_window(daily_revenues: Sequence[float], window: int = 7) -> Tuple[int, float]:
    """Return ``(start_day, total)`` for the highest-earning ``window``-day stretch.

    The revenue counterpart to :func:`ytagent.growth.best_growth_window`:
    it slides over every consecutive run of days rather than fixed calendar
    weeks, so a sponsorship spike that straddles two weeks is still found.
    ``start_day`` indexes into ``daily_revenues``; ties keep the earliest
    window. The total is rounded to cents.

    Raises:
        ValueError: if ``window`` < 1, there are fewer than ``window`` days,
            or any amount is negative.
    """
    if window < 1:
        raise ValueError("window must be at least 1")
    if len(daily_revenues) < window:
        raise ValueError("need at least window daily revenues")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    current = sum(daily_revenues[:window])
    best_start, best_total = 0, current
    for start in range(1, len(daily_revenues) - window + 1):
        current += daily_revenues[start + window - 1] - daily_revenues[start - 1]
        if current > best_total + 1e-9:
            best_start, best_total = start, current
    return best_start, round(best_total, 2)


def worst_revenue_window(daily_revenues: Sequence[float], window: int = 7) -> Tuple[int, float]:
    """Return ``(start_day, total)`` for the lowest-earning ``window``-day stretch.

    The counterpart to :func:`best_revenue_window`, useful for spotting the
    slump a demonetised upload or an ad-rate dip caused. It slides over
    every consecutive run of days; ties keep the earliest window and the
    total is rounded to cents.

    Raises:
        ValueError: if ``window`` < 1, there are fewer than ``window`` days,
            or any amount is negative.
    """
    if window < 1:
        raise ValueError("window must be at least 1")
    if len(daily_revenues) < window:
        raise ValueError("need at least window daily revenues")
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    current = sum(daily_revenues[:window])
    worst_start, worst_total = 0, current
    for start in range(1, len(daily_revenues) - window + 1):
        current += daily_revenues[start + window - 1] - daily_revenues[start - 1]
        if current < worst_total - 1e-9:
            worst_start, worst_total = start, current
    return worst_start, round(worst_total, 2)


def weekday_revenue_share(daily_revenues: Sequence[float], start_weekday: int = 0) -> Dict[str, float]:
    """Return the percentage of total revenue earned on each day of the week.

    Generalises :func:`weekend_revenue_share` to all seven days, using the
    totals from :func:`revenue_by_weekday`. An even split would give about
    14.29% per day, so a day well above that is a good upload target.
    Every weekday is returned in Monday-to-Sunday order, rounded to two
    decimals; all shares are ``0.0`` when nothing was earned.

    Raises:
        ValueError: if ``start_weekday`` is outside 0-6 or any amount is negative.
    """
    totals = revenue_by_weekday(daily_revenues, start_weekday)
    overall = sum(totals.values())
    if overall == 0:
        return {name: 0.0 for name in totals}
    return {name: round(total / overall * 100, 2) for name, total in totals.items()}


def revenue_window_range(daily_revenues: Sequence[float], window: int = 7) -> float:
    """Return the gap between the best and worst ``window``-day revenue totals.

    Combines :func:`best_revenue_window` and :func:`worst_revenue_window`
    into one number: how much more the strongest stretch earned than the
    weakest one. A small range means income is steady from week to week;
    a large one points to a spike or slump worth investigating. The result
    is rounded to cents and is ``0.0`` when only one window fits.

    Raises:
        ValueError: if ``window`` < 1, there are fewer than ``window`` days,
            or any amount is negative.
    """
    _, best_total = best_revenue_window(daily_revenues, window)
    _, worst_total = worst_revenue_window(daily_revenues, window)
    return round(best_total - worst_total, 2)


def longest_rising_revenue_streak(daily_revenues: Sequence[float]) -> int:
    """Return the longest run of days where revenue beat the previous day.

    Counts consecutive day-over-day increases, so ``[1.0, 2.0, 3.0, 2.5,
    4.0]`` gives ``2`` (1 -> 2 -> 3). A long streak signals sustained
    momentum, for example while a video keeps gaining traction. Flat days
    break the streak. Fewer than two days gives ``0``.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    longest = current = 0
    for previous, amount in zip(daily_revenues, daily_revenues[1:]):
        current = current + 1 if amount > previous else 0
        longest = max(longest, current)
    return longest


def longest_falling_revenue_streak(daily_revenues: Sequence[float]) -> int:
    """Return the longest run of days where revenue dropped below the previous day.

    The mirror of :func:`longest_rising_revenue_streak`: ``[5.0, 4.0, 3.0,
    3.5, 2.0]`` gives ``2`` (5 -> 4 -> 3). A long slide can flag a video
    losing traction or an ad-rate dip worth investigating. Flat days break
    the streak. Fewer than two days gives ``0``.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    longest = current = 0
    for previous, amount in zip(daily_revenues, daily_revenues[1:]):
        current = current + 1 if amount < previous else 0
        longest = max(longest, current)
    return longest


def largest_revenue_jump(daily_revenues: Sequence[float]) -> Optional[Tuple[int, float]]:
    """Return ``(day, increase)`` for the biggest day-over-day revenue gain.

    ``day`` is the index of the day that earned more than the one before it,
    which is usually the day worth cross-checking against uploads or a viral
    video. ``[2.0, 2.5, 9.0, 3.0]`` gives ``(2, 6.5)``; ties go to the
    earliest day. Returns ``None`` when revenue never rose or fewer than two
    days are given. The increase is rounded to cents.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    best: Optional[Tuple[int, float]] = None
    for day in range(1, len(daily_revenues)):
        increase = daily_revenues[day] - daily_revenues[day - 1]
        if increase > 0 and (best is None or increase > best[1]):
            best = (day, increase)
    if best is None:
        return None
    return best[0], round(best[1], 2)


def largest_revenue_drop(daily_revenues: Sequence[float]) -> Optional[Tuple[int, float]]:
    """Return ``(day, decrease)`` for the biggest day-over-day revenue fall.

    The mirror of :func:`largest_revenue_jump`: ``day`` is the index of the
    day that earned less than the one before it, the one to check for a
    demonetized video, a claim or an ad-rate dip. ``[2.0, 9.0, 3.0, 2.5]``
    gives ``(2, 6.0)``; ties go to the earliest day. The decrease is reported
    as a positive amount rounded to cents. Returns ``None`` when revenue
    never fell or fewer than two days are given.

    Raises:
        ValueError: if any amount is negative.
    """
    if any(amount < 0 for amount in daily_revenues):
        raise ValueError("daily revenues must be non-negative")
    worst: Optional[Tuple[int, float]] = None
    for day in range(1, len(daily_revenues)):
        decrease = daily_revenues[day - 1] - daily_revenues[day]
        if decrease > 0 and (worst is None or decrease > worst[1]):
            worst = (day, decrease)
    if worst is None:
        return None
    return worst[0], round(worst[1], 2)


def days_since_best_revenue_day(daily_revenues: Sequence[float]) -> int:
    """Return how many days have passed since the highest-earning day.

    Uses the day from :func:`best_revenue_day` (ties go to the earliest day)
    and counts to the last entry, so ``0`` means the latest day set the
    record. ``[2.0, 9.0, 3.0, 4.0]`` peaked on day 1, giving ``2``. A long
    gap after a viral spike shows how far income has settled since.

    Raises:
        ValueError: if the series is empty or any amount is negative.
    """
    day, _ = best_revenue_day(daily_revenues)
    return len(daily_revenues) - 1 - day
