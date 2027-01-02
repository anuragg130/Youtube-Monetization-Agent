"""pandas helpers for daily channel analytics exports."""
from typing import Dict, Optional, Sequence

import pandas as pd

from ytagent.growth import average_daily_growth

REQUIRED_COLUMNS = ("date", "subscribers", "watch_hours")


def _require_columns(df: pd.DataFrame, columns: Sequence[str] = REQUIRED_COLUMNS) -> None:
    """Raise ``ValueError`` naming every column of ``columns`` absent from ``df``."""
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"missing columns: {', '.join(missing)}")


def summarize_daily_frame(df: pd.DataFrame) -> Dict[str, float]:
    """Summarise a DataFrame of daily cumulative totals.

    ``df`` needs ``date``, ``subscribers`` and ``watch_hours`` columns; rows
    are sorted by date first so unordered exports work. The returned average
    daily gains can be passed to :func:`ytagent.progress.days_to_eligibility`.

    Raises:
        ValueError: if a required column is missing or there are fewer than two rows.
    """
    _require_columns(df)
    if len(df) < 2:
        raise ValueError("need at least two rows")
    ordered = df.assign(date=pd.to_datetime(df["date"])).sort_values("date")
    latest = ordered.iloc[-1]
    return {
        "days": int((ordered["date"].iloc[-1] - ordered["date"].iloc[0]).days),
        "subscribers": int(latest["subscribers"]),
        "watch_hours": float(latest["watch_hours"]),
        "subs_per_day": average_daily_growth(ordered["subscribers"].tolist()),
        "hours_per_day": average_daily_growth(ordered["watch_hours"].tolist()),
    }


def add_daily_gains(df: pd.DataFrame) -> pd.DataFrame:
    """Return a date-sorted copy of ``df`` with per-day gain columns.

    Adds ``new_subscribers`` and ``new_watch_hours`` from the day-over-day
    difference of the cumulative totals. The first row has no prior day, so
    its gains are 0. The input DataFrame is not modified.

    Raises:
        ValueError: if a required column is missing.
    """
    _require_columns(df)
    ordered = df.assign(date=pd.to_datetime(df["date"])).sort_values("date").reset_index(drop=True)
    ordered["new_subscribers"] = ordered["subscribers"].diff().fillna(0).astype(int)
    ordered["new_watch_hours"] = ordered["watch_hours"].diff().fillna(0.0)
    return ordered


def filter_date_range(df: pd.DataFrame, start: Optional[str] = None, end: Optional[str] = None) -> pd.DataFrame:
    """Return the rows of ``df`` whose ``date`` falls within ``[start, end]``.

    Either bound may be omitted. Dates are parsed with :func:`pandas.to_datetime`
    and the result is sorted by date, ready for :func:`summarize_daily_frame`
    when only a recent window (e.g. the last 28 days) is of interest.

    Raises:
        ValueError: if the ``date`` column is missing or ``start`` is after ``end``.
    """
    if "date" not in df.columns:
        raise ValueError("missing columns: date")
    low = pd.to_datetime(start) if start is not None else None
    high = pd.to_datetime(end) if end is not None else None
    if low is not None and high is not None and low > high:
        raise ValueError("start must not be after end")
    ordered = df.assign(date=pd.to_datetime(df["date"])).sort_values("date")
    mask = pd.Series(True, index=ordered.index)
    if low is not None:
        mask &= ordered["date"] >= low
    if high is not None:
        mask &= ordered["date"] <= high
    return ordered[mask].reset_index(drop=True)


def weekly_gains(df: pd.DataFrame) -> pd.DataFrame:
    """Return new subscribers and watch hours gained per calendar week.

    Builds on :func:`add_daily_gains` and resamples by week ending Sunday,
    so the result is indexed by ``week_ending`` with ``new_subscribers`` and
    ``new_watch_hours`` columns. Handy for weekly creator reports.

    Raises:
        ValueError: if a required column is missing.
    """
    gains = add_daily_gains(df).set_index("date")
    weekly = gains[["new_subscribers", "new_watch_hours"]].resample("W-SUN").sum()
    weekly.index.name = "week_ending"
    return weekly


def best_day(df: pd.DataFrame, column: str = "new_subscribers") -> Dict[str, object]:
    """Return the date with the largest daily gain in ``column``.

    Gains come from :func:`add_daily_gains`, so ``column`` must be
    ``new_subscribers`` or ``new_watch_hours``. Ties go to the earliest date.
    The result is ``{"date": "YYYY-MM-DD", "gain": value}``.

    Raises:
        ValueError: if ``column`` is unsupported, a required column is
            missing, or there are fewer than two rows.
    """
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError("column must be 'new_subscribers' or 'new_watch_hours'")
    if len(df) < 2:
        raise ValueError("need at least two rows")
    gains = add_daily_gains(df).iloc[1:]
    row = gains.loc[gains[column].idxmax()]
    return {"date": row["date"].strftime("%Y-%m-%d"), "gain": row[column].item()}


def worst_day(df: pd.DataFrame, column: str = "new_subscribers") -> Dict[str, object]:
    """Return the date with the smallest daily gain in ``column``.

    The counterpart of :func:`best_day`, useful for spotting days where a
    channel lost subscribers. Ties go to the earliest date and the result is
    ``{"date": "YYYY-MM-DD", "gain": value}``.

    Raises:
        ValueError: if ``column`` is unsupported, a required column is
            missing, or there are fewer than two rows.
    """
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError("column must be 'new_subscribers' or 'new_watch_hours'")
    if len(df) < 2:
        raise ValueError("need at least two rows")
    gains = add_daily_gains(df).iloc[1:]
    row = gains.loc[gains[column].idxmin()]
    return {"date": row["date"].strftime("%Y-%m-%d"), "gain": row[column].item()}


def monthly_gains(df: pd.DataFrame) -> pd.DataFrame:
    """Return new subscribers and watch hours gained per calendar month.

    The monthly counterpart of :func:`weekly_gains`: gains come from
    :func:`add_daily_gains` and are summed per month, giving a DataFrame
    indexed by ``month`` (``"YYYY-MM"`` strings) with ``new_subscribers`` and
    ``new_watch_hours`` columns. Months with no rows are omitted.

    Raises:
        ValueError: if a required column is missing.
    """
    gains = add_daily_gains(df)
    month = gains["date"].dt.strftime("%Y-%m").rename("month")
    return gains.groupby(month)[["new_subscribers", "new_watch_hours"]].sum()


def monthly_change_percent(df: pd.DataFrame, column: str = "new_subscribers") -> pd.Series:
    """Return the month-over-month percentage change of a :func:`monthly_gains` column.

    Indexed by ``month`` like :func:`monthly_gains`; the first month is
    dropped because it has nothing to compare against. A month following
    one with zero gains yields ``NaN`` rather than infinity.

    Raises:
        ValueError: if a required column is missing or ``column`` is not
            ``new_subscribers`` or ``new_watch_hours``.
    """
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError(f"unknown column {column!r}")
    monthly = monthly_gains(df)[column].astype(float)
    previous = monthly.shift(1).where(lambda s: s != 0)
    return ((monthly - previous) / previous * 100).iloc[1:].round(2)


def add_rolling_gains(df: pd.DataFrame, window: int = 7) -> pd.DataFrame:
    """Return :func:`add_daily_gains` output with rolling-average gain columns.

    Adds ``avg_new_subscribers`` and ``avg_new_watch_hours``: the mean daily
    gain over the trailing ``window`` rows. The first ``window - 1`` rows use
    however many days are available, so short exports still get a value.
    Smoothing like this makes week-to-week trends easier to read than the
    raw, spiky daily numbers.

    Raises:
        ValueError: if a required column is missing or ``window`` < 1.
    """
    if window < 1:
        raise ValueError("window must be at least 1")
    gains = add_daily_gains(df)
    rolling = gains[["new_subscribers", "new_watch_hours"]].rolling(window, min_periods=1).mean()
    gains["avg_new_subscribers"] = rolling["new_subscribers"]
    gains["avg_new_watch_hours"] = rolling["new_watch_hours"]
    return gains


def average_gain_by_weekday(df: pd.DataFrame, column: str = "new_subscribers") -> pd.Series:
    """Return the mean daily gain for each day of the week.

    Uses :func:`add_daily_gains` and skips the first row, whose gain is 0
    only because it has no prior day. The result is indexed by weekday name
    (``"Monday"`` ... ``"Sunday"``) in calendar order, with weekdays absent
    from the export left out. Useful for picking upload days.

    Raises:
        ValueError: if a required column is missing, ``column`` is not a gain
            column, or there are fewer than two rows.
    """
    gains = add_daily_gains(df)
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError("column must be 'new_subscribers' or 'new_watch_hours'")
    if len(gains) < 2:
        raise ValueError("need at least two rows")
    gains = gains.iloc[1:]
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    means = gains.groupby(gains["date"].dt.day_name())[column].mean()
    return means.reindex([day for day in order if day in means.index])


def median_gain_by_weekday(df: pd.DataFrame, column: str = "new_subscribers") -> pd.Series:
    """Return the median daily gain for each day of the week.

    A robust alternative to :func:`average_gain_by_weekday`: one viral
    Tuesday can make every Tuesday look strong in the mean, while the median
    reflects what a typical Tuesday brings. Skips the first row (no prior
    day) and is indexed by weekday name in calendar order, leaving out
    weekdays absent from the export.

    Raises:
        ValueError: if a required column is missing, ``column`` is not a gain
            column, or there are fewer than two rows.
    """
    gains = add_daily_gains(df)
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError("column must be 'new_subscribers' or 'new_watch_hours'")
    if len(gains) < 2:
        raise ValueError("need at least two rows")
    gains = gains.iloc[1:]
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    medians = gains.groupby(gains["date"].dt.day_name())[column].median()
    return medians.reindex([day for day in order if day in medians.index])


def top_days(df: pd.DataFrame, column: str = "new_subscribers", n: int = 5) -> pd.DataFrame:
    """Return the ``n`` days with the largest gains in ``column``.

    Extends :func:`best_day` to a ranked list: the result has ``date`` and
    ``column`` columns, sorted by gain descending with ties broken by the
    earlier date. The first row of the export is skipped because it has no
    prior day to compare against.

    Raises:
        ValueError: if ``column`` is unsupported, ``n`` < 1, a required
            column is missing, or there are fewer than two rows.
    """
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError("column must be 'new_subscribers' or 'new_watch_hours'")
    if n < 1:
        raise ValueError("n must be at least 1")
    if len(df) < 2:
        raise ValueError("need at least two rows")
    gains = add_daily_gains(df).iloc[1:]
    ranked = gains.sort_values([column, "date"], ascending=[False, True], kind="mergesort")
    return ranked[["date", column]].head(n).reset_index(drop=True)


def fill_missing_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Return ``df`` with one row per calendar day between its first and last date.

    Analytics exports sometimes skip days. Because ``subscribers`` and
    ``watch_hours`` are cumulative totals, a missing day is filled with the
    previous day's totals (a zero gain) rather than interpolated. Rows are
    sorted by date, duplicate dates keep their last row, and column dtypes
    are preserved (integer subscriber counts stay integers).

    Raises:
        ValueError: if a required column is missing or ``df`` is empty.
    """
    _require_columns(df)
    if df.empty:
        raise ValueError("need at least one row")
    ordered = df.assign(date=pd.to_datetime(df["date"])).sort_values("date")
    ordered = ordered.drop_duplicates("date", keep="last").set_index("date")
    full_range = pd.date_range(ordered.index[0], ordered.index[-1], freq="D")
    filled = ordered.reindex(full_range).ffill()
    # reindexing introduces NaN, which upcasts int columns; restore them
    filled = filled.astype(ordered.dtypes.to_dict())
    return filled.rename_axis("date").reset_index()


def days_meeting_target(df: pd.DataFrame, target: float, column: str = "new_subscribers") -> pd.DataFrame:
    """Return the days whose daily gain in ``column`` reached ``target``.

    Gains come from :func:`add_daily_gains`, so the first row (which has no
    prior day) is never counted. The result keeps ``date`` and ``column`` in
    date order; ``len()`` of it is the number of days the goal was hit.

    Raises:
        ValueError: if a required column is missing, ``column`` is not a
            gain column, or ``target`` is negative.
    """
    if target < 0:
        raise ValueError("target must be non-negative")
    gains = add_daily_gains(df)
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError(f"unknown gain column: {column}")
    hits = gains.iloc[1:]
    hits = hits[hits[column] >= target]
    return hits[["date", column]].reset_index(drop=True)


def target_hit_rate(df: pd.DataFrame, target: float, column: str = "new_subscribers") -> float:
    """Return the percentage of days whose gain in ``column`` reached ``target``.

    Uses :func:`days_meeting_target` for the hits and counts every day after
    the first (which has no prior day) as an opportunity, so 2 hits over 3
    comparable days gives ``66.67``.

    Raises:
        ValueError: as for :func:`days_meeting_target`, or if there are fewer
            than two rows.
    """
    if len(df) < 2:
        raise ValueError("need at least two rows")
    hits = days_meeting_target(df, target, column=column)
    return round(len(hits) / (len(df) - 1) * 100, 2)


def bottom_days(df: pd.DataFrame, column: str = "new_subscribers", n: int = 5) -> pd.DataFrame:
    """Return the ``n`` days with the smallest gains in ``column``.

    The counterpart to :func:`top_days`, useful for spotting the slow or
    losing days worth investigating. The result has ``date`` and ``column``
    columns, sorted by gain ascending with ties broken by the earlier date.
    The first row of the export is skipped because it has no prior day.

    Raises:
        ValueError: if ``column`` is unsupported, ``n`` < 1, a required
            column is missing, or there are fewer than two rows.
    """
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError("column must be 'new_subscribers' or 'new_watch_hours'")
    if n < 1:
        raise ValueError("n must be at least 1")
    if len(df) < 2:
        raise ValueError("need at least two rows")
    gains = add_daily_gains(df).iloc[1:]
    ranked = gains.sort_values([column, "date"], ascending=[True, True], kind="mergesort")
    return ranked[["date", column]].head(n).reset_index(drop=True)


def longest_target_streak(df: pd.DataFrame, target: float, column: str = "new_subscribers") -> int:
    """Return the most consecutive days whose gain in ``column`` reached ``target``.

    Complements :func:`target_hit_rate`: two channels can hit a goal on half
    their days, but one doing it in a single run is more consistent than one
    scattering hits. Gains come from :func:`add_daily_gains`, so the first
    row never counts. Rows are assumed to be one per calendar day; use
    :func:`fill_missing_dates` first if the export has gaps.

    Raises:
        ValueError: as for :func:`days_meeting_target`.
    """
    if target < 0:
        raise ValueError("target must be non-negative")
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError(f"unknown gain column: {column}")
    gains = add_daily_gains(df).iloc[1:]
    best = current = 0
    for value in gains[column]:
        current = current + 1 if value >= target else 0
        best = max(best, current)
    return best


def target_shortfall(df: pd.DataFrame, target: float, column: str = "new_subscribers") -> float:
    """Return the total amount by which daily gains in ``column`` missed ``target``.

    Where :func:`target_hit_rate` only counts misses, this weighs them: a day
    gaining 10 against a target of 20 adds 10, while days at or above the
    target add nothing. Gains come from :func:`add_daily_gains`, so the first
    row never counts. Useful for "how far behind plan are we?" reporting.

    Raises:
        ValueError: as for :func:`days_meeting_target`.
    """
    if target < 0:
        raise ValueError("target must be non-negative")
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError(f"unknown gain column: {column}")
    gains = add_daily_gains(df).iloc[1:][column]
    return float((target - gains).clip(lower=0).sum())


def target_hit_rate_by_weekday(
    df: pd.DataFrame, target: float, column: str = "new_subscribers"
) -> pd.Series:
    """Return, per weekday, the percentage of days whose gain reached ``target``.

    Combines :func:`target_hit_rate` with :func:`average_gain_by_weekday`:
    rather than the mean gain, it shows how reliably each day of the week
    meets the goal, which is less swayed by a single viral day. The first row
    is skipped because it has no prior day. The result is indexed by weekday
    name in calendar order, with weekdays absent from the export left out,
    and values are rounded to two decimals.

    Raises:
        ValueError: if a required column is missing, ``column`` is not a gain
            column, ``target`` is negative, or there are fewer than two rows.
    """
    if target < 0:
        raise ValueError("target must be non-negative")
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError("column must be 'new_subscribers' or 'new_watch_hours'")
    gains = add_daily_gains(df)
    if len(gains) < 2:
        raise ValueError("need at least two rows")
    gains = gains.iloc[1:]
    hit = (gains[column] >= target).astype(float)
    rates = hit.groupby(gains["date"].dt.day_name()).mean() * 100
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return rates.reindex([day for day in order if day in rates.index]).round(2)


def weekend_vs_weekday_gain(df: pd.DataFrame, column: str = "new_subscribers") -> Dict[str, float]:
    """Compare the mean daily gain on weekends with that on weekdays.

    Returns ``{"weekday": ..., "weekend": ..., "weekend_lift_percent": ...}``
    where the lift is how much higher (or, if negative, lower) the weekend
    average is than the weekday one. Like :func:`average_gain_by_weekday`,
    the first row is skipped because it has no prior day. A side with no
    days averages 0.0, and the lift is 0.0 when the weekday average is 0.

    Raises:
        ValueError: if a required column is missing, ``column`` is not a gain
            column, or there are fewer than two rows.
    """
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError("column must be 'new_subscribers' or 'new_watch_hours'")
    gains = add_daily_gains(df)
    if len(gains) < 2:
        raise ValueError("need at least two rows")
    gains = gains.iloc[1:]
    is_weekend = gains["date"].dt.dayofweek >= 5
    weekday = float(gains.loc[~is_weekend, column].mean()) if (~is_weekend).any() else 0.0
    weekend = float(gains.loc[is_weekend, column].mean()) if is_weekend.any() else 0.0
    lift = (weekend - weekday) / weekday * 100 if weekday else 0.0
    return {
        "weekday": round(weekday, 2),
        "weekend": round(weekend, 2),
        "weekend_lift_percent": round(lift, 2),
    }


def best_month(df: pd.DataFrame, column: str = "new_subscribers") -> Dict[str, object]:
    """Return the calendar month with the largest total gain in ``column``.

    The monthly counterpart of :func:`best_day`, built on
    :func:`monthly_gains`. Ties go to the earliest month. The result is
    ``{"month": "YYYY-MM", "gain": value}``.

    Raises:
        ValueError: if ``column`` is unsupported, a required column is
            missing, or ``df`` is empty.
    """
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError("column must be 'new_subscribers' or 'new_watch_hours'")
    if df.empty:
        raise ValueError("need at least one row")
    monthly = monthly_gains(df)[column]
    month = monthly.idxmax()
    return {"month": month, "gain": monthly[month].item()}


def worst_month(df: pd.DataFrame, column: str = "new_subscribers") -> Dict[str, object]:
    """Return the calendar month with the smallest total gain in ``column``.

    The counterpart of :func:`best_month`, useful for spotting slow periods.
    Ties go to the earliest month. The result is
    ``{"month": "YYYY-MM", "gain": value}``.

    Raises:
        ValueError: if ``column`` is unsupported, a required column is
            missing, or ``df`` is empty.
    """
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError("column must be 'new_subscribers' or 'new_watch_hours'")
    if df.empty:
        raise ValueError("need at least one row")
    monthly = monthly_gains(df)[column]
    month = monthly.idxmin()
    return {"month": month, "gain": monthly[month].item()}


def best_gain_weekday(df: pd.DataFrame, column: str = "new_subscribers") -> Dict[str, object]:
    """Return the weekday with the highest mean gain in ``column``.

    Builds on :func:`average_gain_by_weekday` and returns
    ``{"weekday": name, "average_gain": mean}`` with the mean rounded to two
    decimals. Ties go to the earlier weekday in calendar order. Handy for a
    one-line "best day to upload" hint.

    Raises:
        ValueError: if a required column is missing, ``column`` is not a gain
            column, or there are fewer than two rows.
    """
    means = average_gain_by_weekday(df, column)
    weekday = means.idxmax()
    return {"weekday": weekday, "average_gain": round(float(means[weekday]), 2)}


def worst_gain_weekday(df: pd.DataFrame, column: str = "new_subscribers") -> Dict[str, object]:
    """Return the weekday with the lowest mean gain in ``column``.

    The counterpart to :func:`best_gain_weekday`, returning
    ``{"weekday": name, "average_gain": mean}`` with the mean rounded to two
    decimals. Ties go to the earlier weekday in calendar order. Useful for
    deciding which day to skip uploads or schedule community posts instead.

    Raises:
        ValueError: if a required column is missing, ``column`` is not a gain
            column, or there are fewer than two rows.
    """
    means = average_gain_by_weekday(df, column)
    weekday = means.idxmin()
    return {"weekday": weekday, "average_gain": round(float(means[weekday]), 2)}


def gain_share_by_weekday(df: pd.DataFrame, column: str = "new_subscribers") -> pd.Series:
    """Return the percentage of the total gain in ``column`` earned on each weekday.

    Where :func:`average_gain_by_weekday` shows a typical day, this shows
    where the growth actually came from, so a weekday that appears often in
    the export carries proportionally more weight. Skips the first row (no
    prior day), is indexed by weekday name in calendar order and rounds to
    two decimals. Every share is 0.0 when the total gain is zero.

    Raises:
        ValueError: if a required column is missing, ``column`` is not a gain
            column, or there are fewer than two rows.
    """
    gains = add_daily_gains(df)
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError("column must be 'new_subscribers' or 'new_watch_hours'")
    if len(gains) < 2:
        raise ValueError("need at least two rows")
    gains = gains.iloc[1:]
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    totals = gains.groupby(gains["date"].dt.day_name())[column].sum()
    totals = totals.reindex([day for day in order if day in totals.index])
    grand_total = totals.sum()
    if grand_total == 0:
        return totals * 0.0
    return (totals / grand_total * 100).round(2)


def first_date_reaching(df: pd.DataFrame, value: float, column: str = "subscribers") -> Optional[pd.Timestamp]:
    """Return the earliest date on which ``column`` was at or above ``value``.

    Works on the cumulative ``subscribers`` or ``watch_hours`` columns, so
    ``first_date_reaching(df, 1000)`` dates the 1K-subscriber milestone and
    ``first_date_reaching(df, 4000, "watch_hours")`` the watch-hour one.
    Rows are sorted by date first, so an unsorted export still gives the
    right answer. Returns ``None`` if the value is never reached.

    Raises:
        ValueError: if a required column is missing or ``column`` is not
            ``subscribers`` or ``watch_hours``.
    """
    _require_columns(df)
    if column not in ("subscribers", "watch_hours"):
        raise ValueError("column must be 'subscribers' or 'watch_hours'")
    ordered = df.assign(date=pd.to_datetime(df["date"])).sort_values("date")
    hits = ordered.loc[ordered[column] >= value, "date"]
    if hits.empty:
        return None
    return hits.iloc[0]


def days_missing_target(df: pd.DataFrame, target: float, column: str = "new_subscribers") -> pd.DataFrame:
    """Return the days whose daily gain in ``column`` fell short of ``target``.

    The counterpart of :func:`days_meeting_target`, with an extra
    ``shortfall`` column giving how far each day missed by, so its sum equals
    :func:`target_shortfall`. Gains come from :func:`add_daily_gains`, so the
    first row (which has no prior day) is never counted. Rows stay in date
    order.

    Raises:
        ValueError: as for :func:`days_meeting_target`.
    """
    if target < 0:
        raise ValueError("target must be non-negative")
    if column not in ("new_subscribers", "new_watch_hours"):
        raise ValueError(f"unknown gain column: {column}")
    gains = add_daily_gains(df).iloc[1:]
    misses = gains.loc[gains[column] < target, ["date", column]].copy()
    misses["shortfall"] = target - misses[column]
    return misses.reset_index(drop=True)
