# YouTube Monetization Agent

Python toolkit for analysing YouTube channel metrics and estimating monetization readiness.

## Usage

```python
from ytagent.eligibility import is_eligible
from ytagent.growth import average_daily_growth, percent_growth
from ytagent.progress import days_to_eligibility, eligibility_gap
from ytagent.revenue import revenue_range

subs_history = [620, 640, 655, 690, 710]
print(is_eligible(710, 2500))                   # False
print(eligibility_gap(710, 2500))               # {'subscribers_needed': 290, 'watch_hours_needed': 1500}
print(percent_growth(subs_history))             # 14.52
rate = average_daily_growth(subs_history)       # 22.5
print(days_to_eligibility(710, 2500, rate, 40)) # 38
print(revenue_range(50_000, 1.5, 4.0))          # {'low': 75.0, 'high': 200.0}
```

### Smoothing and engagement

```python
from ytagent.engagement import channel_engagement_rate
from ytagent.growth import peak_daily_gain, rolling_average

subs_history = [620, 640, 655, 690, 710]
print(rolling_average(subs_history, window=3))  # [638.33, 661.67, 685]
print(peak_daily_gain(subs_history))            # (3, 35) -> biggest jump landed on day 3

videos = [
    {"likes": 120, "comments": 30, "views": 4000},
    {"likes": 45, "comments": 5, "views": 1000},
]
print(channel_engagement_rate(videos))          # 4.0 (% of views, weighted by views)
```

### Forecasting and weekly roll-ups

```python
from ytagent.growth import weekly_totals
from ytagent.revenue import project_monthly_revenue

new_subs = [12, 15, 9, 20, 18, 25, 30, 22, 19, 24]
print(weekly_totals(new_subs))                                # [129, 65] (last week is partial)
print(project_monthly_revenue(2000, 3.0, monetized_share=0.6))  # 108.0
```

### Milestones and analytics exports

```python
import pandas as pd
from ytagent.frame import summarize_daily_frame
from ytagent.milestones import milestone_progress

print(milestone_progress(710))  # (1000, 42.0) -> 42% of the way from 500 to 1,000

df = pd.DataFrame({
    "date": ["2026-11-01", "2026-11-02", "2026-11-03"],
    "subscribers": [690, 700, 710],
    "watch_hours": [2420.0, 2460.0, 2500.0],
})
print(summarize_daily_frame(df))
# {'days': 2, 'subscribers': 710, 'watch_hours': 2500.0, 'subs_per_day': 10, 'hours_per_day': 40.0}
```

### Shorts route and daily gains

```python
from ytagent.frame import add_daily_gains, best_day
from ytagent.shorts import is_shorts_eligible, shorts_gap, shorts_progress_percent

print(is_shorts_eligible(1200, 8_000_000))  # False
print(shorts_gap(1200, 8_000_000))          # {'subscribers_needed': 0, 'shorts_views_needed': 2000000}
print(shorts_progress_percent(1200, 8_000_000))  # {'subscribers': 100.0, 'shorts_views': 80.0}
print(add_daily_gains(df)[["date", "new_subscribers", "new_watch_hours"]])
print(best_day(df))                    # e.g. {'date': '2026-11-02', 'gain': 30}
print(best_day(df, "new_watch_hours"))  # biggest single-day watch-hour gain
```

### Income mix, smoothed gains and milestones passed

```python
from ytagent.frame import add_rolling_gains
from ytagent.milestones import milestones_reached
from ytagent.revenue import revenue_share_by_source

print(revenue_share_by_source({"ads": 300.0, "memberships": 75.0, "super_chat": 25.0}))
# {'ads': 75.0, 'memberships': 18.75, 'super_chat': 6.25}
print(add_rolling_gains(df, window=7)[["date", "avg_new_subscribers"]])  # 7-day trailing mean
print(milestones_reached(1_200))  # [100, 500, 1000]
```

### Weakest day and Shorts-route timing

```python
from ytagent.frame import worst_day
from ytagent.shorts import days_to_shorts_eligibility

print(worst_day(df))  # e.g. {'date': '2026-11-03', 'gain': -5} - a day the channel lost subs
print(days_to_shorts_eligibility(500, 4_000_000, subs_per_day=50, shorts_views_per_day=200_000))  # 30
```

### Milestones crossed and best upload days

`milestones_between` lists the milestones a channel passed during a period
(the starting count is excluded), and `average_gain_by_weekday` averages the
daily subscriber gains of an analytics export by day of the week:

```python
import pandas as pd
from ytagent.frame import average_gain_by_weekday
from ytagent.milestones import milestones_between

print(milestones_between(450, 1_200))  # [500, 1000]

df = pd.read_csv("daily_totals.csv")  # date, subscribers, watch_hours
print(average_gain_by_weekday(df).idxmax())  # e.g. 'Saturday'
```

### Churn, consistency and annualized earnings

`longest_decline_streak` and `positive_day_share` summarise how steady
daily growth is, `average_view_duration_minutes` recovers minutes watched
per view from watch hours, and `annualized_revenue` scales a period's
earnings to a full year:

```python
from ytagent.engagement import average_view_duration_minutes
from ytagent.growth import longest_decline_streak, positive_day_share
from ytagent.revenue import annualized_revenue

print(longest_decline_streak([500, 498, 495, 495, 490, 489]))  # 2
print(positive_day_share([100, 110, 108, 120, 120]))  # 50.0
print(average_view_duration_minutes(250, 3000))  # 5.0
print(annualized_revenue(250, 30))  # 3041.67
```

### Relative growth, interaction mix and milestone dates

Percent changes compare fairly across channel sizes, the interaction mix
shows whether viewers discuss and share or only like, and `milestone_days`
pinpoints when each milestone was first hit:

```python
from ytagent.engagement import interaction_mix
from ytagent.growth import daily_percent_changes
from ytagent.milestones import milestone_days

print(daily_percent_changes([100, 110, 99]))  # [10.0, -10.0]
print(interaction_mix(80, 15, 5))  # {'likes': 80.0, 'comments': 15.0, 'shares': 5.0}
print(milestone_days([90, 120, 480, 510]))  # {100: 1, 500: 3}
```

With a daily export, `ytagent.frame.top_days(df, n=3)` ranks the strongest
gain days for a quick "what worked" review.

### Revenue tracking

```python
from ytagent.revenue import cumulative_revenue, payout_day, rpm_by_video

print(cumulative_revenue([40, 35, 30]))  # [40.0, 75.0, 105.0]
print(payout_day([40, 35, 30]))  # 2 (day the $100 AdSense threshold is reached)
print(rpm_by_video([
    {"title": "tutorial", "revenue": 90.0, "views": 30_000},
    {"title": "vlog", "revenue": 10.0, "views": 10_000},
]))  # {'tutorial': 3.0, 'vlog': 1.0, '__overall__': 2.5}
```

If an export skips days, run it through `ytagent.frame.fill_missing_dates(df)`
first so daily-gain helpers see one row per calendar day.

### Pace checks

`recent_average_growth` looks only at the last few daily changes,
`projected_period_revenue` extrapolates month-end earnings from the pace so
far, and `monthly_change_percent` compares each month's gains with the last:

```python
from ytagent.growth import recent_average_growth
from ytagent.revenue import projected_period_revenue

print(recent_average_growth([100, 110, 120, 125, 128], days=2))  # 4
print(projected_period_revenue(320, days_elapsed=21))  # 457.14
```

`best_revenue_day` finds the top-earning day of an export,
`growth_momentum` compares the latest growth window with the one before, and
`days_meeting_target` lists the days a daily subscriber goal was hit:

```python
from ytagent.growth import growth_momentum
from ytagent.revenue import best_revenue_day

print(best_revenue_day([4.0, 9.25, 3.5]))  # (1, 9.25)
print(growth_momentum([100, 110, 120, 135, 150], days=2))  # 50.0
```

`worst_revenue_day` finds the weakest earning day, `doubling_time_days`
estimates how long the channel takes to double at its compounded pace, and
`target_hit_rate` reports how often a daily subscriber goal was met:

```python
from ytagent.growth import doubling_time_days
from ytagent.revenue import worst_revenue_day

print(worst_revenue_day([4.0, 9.25, 3.5]))  # (2, 3.5)
print(doubling_time_days([1000, 1100, 1210]))  # 7.27
```

### Earnings consistency

`days_to_multiple` generalises doubling time to any growth ratio,
`top_days_revenue_share` shows how much income comes from the best days,
`longest_earning_streak` counts consecutive earning days,
`trailing_revenue_totals` gives the rolling "last N days" figure for every
day, and `revenue_volatility` reports the day-to-day spread of earnings as a
percentage of the average:

```python
from ytagent.growth import days_to_multiple
from ytagent.revenue import (
    longest_earning_streak,
    revenue_volatility,
    top_days_revenue_share,
    trailing_revenue_totals,
)

print(days_to_multiple([1000, 1100, 1210], 3))  # 11.53
print(top_days_revenue_share([4.0, 9.25, 3.5, 3.25], 1))  # 46.25
print(longest_earning_streak([3.0, 0.0, 2.0, 4.5, 1.0]))  # 3
print(trailing_revenue_totals([1.0, 2.0, 3.0, 4.0], window=2))  # [3.0, 5.0, 7.0]
print(revenue_volatility([8.0, 10.0, 12.0]))  # 20.0
```

Find which uploads convert viewers into subscribers, how concentrated
earnings are, and when the next subscriber milestone lands:

```python
import datetime
from ytagent.engagement import conversion_rates_by_video
from ytagent.milestones import next_milestone_date
from ytagent.revenue import days_for_revenue_share

videos = [
    {"title": "Intro", "new_subscribers": 12, "views": 4000},
    {"title": "Deep dive", "new_subscribers": 30, "views": 3000},
]
print(conversion_rates_by_video(videos))  # {'Intro': 3.0, 'Deep dive': 10.0}
print(days_for_revenue_share([1.0, 1.0, 8.0]))  # 1 day earned half the revenue
print(next_milestone_date(750, 20, today=datetime.date(2026, 1, 1)))  # 2026-01-14
```

Spell out what is still missing, plan a Shorts push against a deadline,
and check how even daily growth and revenue are:

```python
from ytagent.eligibility import missing_requirements
from ytagent.growth import daily_gain_percentile
from ytagent.revenue import revenue_gini
from ytagent.shorts import shorts_views_needed_per_day

print(missing_requirements(800, 4500))  # ['200 more subscribers']
print(shorts_views_needed_per_day(8_000_000, 20))  # 100000
print(daily_gain_percentile([0, 10, 30, 35, 85], 75))  # 20
print(revenue_gini([0.0, 0.0, 0.0, 10.0]))  # 0.75 -> one day earned it all
```

Compare the latest period with the one before it, the way YouTube Studio's
"vs previous 28 days" does, and see how far rolling revenue has fallen from
its best stretch:

```python
from ytagent.revenue import max_revenue_drawdown, period_over_period_revenue_change

print(period_over_period_revenue_change([1, 1, 2, 2], window=2))  # 100.0
print(max_revenue_drawdown([5, 5, 1, 1, 4, 4], window=2))  # 80.0
```

`average_earning_day_revenue` averages only the days that earned anything,
so channels that earn mainly on upload days can see how strong those days
are. Combined with `earning_day_share` it reconstructs the overall total:

```python
from ytagent.revenue import average_earning_day_revenue, earning_day_share

daily = [0.0, 4.0, 0.0, 6.0]
print(average_earning_day_revenue(daily))  # 5.0
print(earning_day_share(daily))  # 50.0
```

### Spikes, streaks and shortfalls

Check whether growth came from a few spike days, how earning days cluster,
and how far behind a daily goal the channel is:

```python
import pandas as pd

from ytagent.engagement import channel_conversion_rate
from ytagent.frame import target_shortfall
from ytagent.growth import top_days_gain_share
from ytagent.milestones import subscribers_to_next_milestone
from ytagent.revenue import earning_streaks

print(top_days_gain_share([100, 110, 200, 205, 215]))  # 78.26
print(earning_streaks([3.0, 0.0, 2.0, 4.5, 0.0, 1.0]))  # [1, 2, 1]
print(subscribers_to_next_milestone(750))  # 250
print(channel_conversion_rate([
    {"new_subscribers": 90, "views": 9000},
    {"new_subscribers": 10, "views": 1000},
]))  # 10.0

df = pd.DataFrame({
    "date": ["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-04"],
    "subscribers": [100, 110, 130, 155],
    "watch_hours": [10.0, 12.5, 16.0, 21.0],
})
print(target_shortfall(df, 20))  # 10.0
```

### Weak spots and best days

`bottom_videos_by_conversion` lists the uploads converting the fewest
viewers into subscribers (ignoring videos below `min_views`),
`top_revenue_day_indices` finds which days earned the most, and
`target_hit_rate_by_weekday` shows how reliably each day of the week meets a
daily gain goal:

```python
import pandas as pd

from ytagent.engagement import bottom_videos_by_conversion
from ytagent.frame import target_hit_rate_by_weekday
from ytagent.revenue import top_revenue_day_indices

videos = [
    {"title": "a", "new_subscribers": 5, "views": 1000},
    {"title": "b", "new_subscribers": 30, "views": 2000},
    {"title": "d", "new_subscribers": 0, "views": 40},
]
print(bottom_videos_by_conversion(videos, n=2, min_views=500))  # [('a', 5.0), ('b', 15.0)]
print(top_revenue_day_indices([5.0, 0.0, 9.0, 5.0], n=2))  # [2, 0]

df = pd.DataFrame({
    "date": pd.date_range("2026-01-01", periods=10),
    "subscribers": [100, 110, 130, 155, 160, 170, 175, 190, 195, 225],
    "watch_hours": [10.0] * 10,
})
print(target_hit_rate_by_weekday(df, 8)["Friday"])  # 50.0
```

### Weakest uploads, weekend lift and income mix

`bottom_videos_by_engagement` is the counterpart of `top_videos_by_engagement`
(videos with no views are skipped), `weekend_vs_weekday_gain` compares the
average daily gain on Saturdays and Sundays with the rest of the week, and
`revenue_diversification` scores how evenly earnings are spread across
sources (0 = a single source):

```python
import pandas as pd

from ytagent.engagement import bottom_videos_by_engagement
from ytagent.frame import weekend_vs_weekday_gain
from ytagent.revenue import revenue_diversification

videos = [
    {"title": "Intro", "likes": 40, "comments": 10, "views": 1000},
    {"title": "Vlog", "likes": 6, "comments": 2, "views": 800},
    {"title": "Tutorial", "likes": 90, "comments": 30, "views": 2000},
]
print(bottom_videos_by_engagement(videos, n=2))  # [('Vlog', 1.0), ('Intro', 5.0)]

df = pd.DataFrame({
    "date": pd.date_range("2026-11-27", periods=5),  # Friday to Tuesday
    "subscribers": [100, 130, 160, 180, 200],
    "watch_hours": [0.0, 1.0, 2.0, 3.0, 4.0],
})
print(weekend_vs_weekday_gain(df))
# {'weekday': 20.0, 'weekend': 30.0, 'weekend_lift_percent': 50.0}

print(revenue_diversification({"ads": 300.0, "memberships": 100.0}))  # 0.375
```

### Standout uploads, best months and revenue trend

`outperforming_videos` is the counterpart of `underperforming_videos` and
flags uploads engaging well above the channel's view-weighted rate,
`best_month` finds the calendar month with the largest gain, and
`revenue_trend_slope` fits a straight line through daily earnings so one
spike does not decide whether revenue is trending up:

```python
import pandas as pd

from ytagent.engagement import outperforming_videos
from ytagent.frame import best_month
from ytagent.revenue import revenue_trend_slope

videos = [
    {"title": "Intro", "likes": 40, "comments": 10, "views": 1000},
    {"title": "Short", "likes": 180, "comments": 20, "views": 1000},
    {"title": "Vlog", "likes": 5, "comments": 0, "views": 1000},
]
print(outperforming_videos(videos))  # [('Short', 20.0)]

df = pd.DataFrame({
    "date": ["2026-10-30", "2026-10-31", "2026-11-01", "2026-11-02"],
    "subscribers": [100, 120, 160, 170],
    "watch_hours": [10.0, 12.0, 13.0, 20.0],
})
print(best_month(df))  # {'month': '2026-11', 'gain': 50}

print(revenue_trend_slope([1.0, 2.0, 2.0, 4.0]))  # 0.9
```

### Growth runs and revenue run rate

`growth_streaks` lists every run of consecutive days with a positive gain
(where `longest_growth_streak` keeps only the best one), and
`revenue_run_rate` projects a period's earnings from the most recent days
only, so it reacts to a new hit video faster than `projected_period_revenue`:

```python
from ytagent.growth import growth_streaks
from ytagent.revenue import revenue_run_rate

print(growth_streaks([10, 12, 15, 15, 18, 17, 19, 20, 21]))  # [2, 1, 3]
print(revenue_run_rate([1, 1, 1, 4, 4], window=2))           # 120.0
print(revenue_run_rate([2.5] * 7, days=365))                 # 912.5
```

### Shareability and weakest earning days

`share_to_like_ratios_by_video` maps each upload to its shares per 100
likes, showing which videos people pass on rather than just approve of, and
`bottom_revenue_day_indices` is the counterpart of `top_revenue_day_indices`,
pointing at the lowest days that still earned something:

```python
from ytagent.engagement import share_to_like_ratios_by_video
from ytagent.revenue import bottom_revenue_day_indices

videos = [
    {"title": "Intro", "shares": 15, "likes": 300},
    {"title": "Short", "shares": 1, "likes": 3},
]
print(share_to_like_ratios_by_video(videos))  # {'Intro': 5.0, 'Short': 33.33}

print(bottom_revenue_day_indices([5.0, 0.0, 9.0, 2.0], n=2))  # [3, 0]
```

### Share rate per video

`shares_per_thousand_views_by_video` normalises shares by reach, so a small
upload that travels well stands out next to a big one. Videos with no views
map to `0.0`, and repeated titles raise `ValueError`:

```python
from ytagent.engagement import shares_per_thousand_views_by_video

videos = [
    {"title": "Intro", "shares": 25, "views": 5000},
    {"title": "Short", "shares": 1, "views": 300},
]
print(shares_per_thousand_views_by_video(videos))  # {'Intro': 5.0, 'Short': 3.33}
```

### Like rate per video and slowest month

`likes_per_thousand_views_by_video` completes the per-video thousand-view
helpers next to the comment and share versions, and `worst_month` is the
counterpart of `best_month`, pointing at the calendar month with the
smallest gain:

```python
import pandas as pd

from ytagent.engagement import likes_per_thousand_views_by_video
from ytagent.frame import worst_month

videos = [
    {"title": "Intro", "likes": 400, "views": 8000},
    {"title": "Short", "likes": 20, "views": 600},
]
print(likes_per_thousand_views_by_video(videos))  # {'Intro': 50.0, 'Short': 33.33}

df = pd.DataFrame({
    "date": ["2026-10-31", "2026-11-01", "2026-11-02", "2026-12-01"],
    "subscribers": [120, 160, 170, 175],
    "watch_hours": [12.0, 13.0, 20.0, 21.0],
})
print(worst_month(df))  # {'month': '2026-10', 'gain': 0}
```

### Dry spells and milestone pacing

`dry_streaks` lists every run of zero-revenue days and `average_dry_streak`
condenses them into one number, while `days_between_milestones` shows how long
each subscriber milestone took after the previous one (shrinking gaps mean
growth is speeding up):

```python
from ytagent.milestones import days_between_milestones
from ytagent.revenue import average_dry_streak, dry_streaks

daily = [3.0, 0.0, 0.0, 2.0, 0.0]
print(dry_streaks(daily))         # [2, 1]
print(average_dry_streak(daily))  # 1.5

print(days_between_milestones([90, 120, 480, 510, 1020]))  # {500: 2, 1000: 1}
```

To plan against a deadline instead, `subs_per_day_for_next_milestone` gives
the daily gain needed to reach the next milestone in time:

```python
from ytagent.milestones import subs_per_day_for_next_milestone

print(subs_per_day_for_next_milestone(750, 10))  # 25.0
```

### Weekday earnings and best growth stretch

`revenue_by_weekday` totals daily earnings per day of the week (pass the
weekday of the first entry, 0 = Monday), and `best_growth_window` slides over
cumulative totals to find the strongest run of gains, even one that spans two
calendar weeks:

```python
from ytagent.growth import best_growth_window
from ytagent.revenue import revenue_by_weekday

totals = revenue_by_weekday([5.0, 3.5], start_weekday=5)
print(totals["Saturday"], totals["Sunday"])  # 5.0 3.5

subs = [100, 101, 102, 103, 104, 105, 106, 150, 200, 201]
print(best_growth_window(subs, window=2))  # (6, 94)
```

### Slumps, best weekdays and eligibility cushions

`worst_growth_window` is the mirror of `best_growth_window` and finds the
weakest stretch (negative when subscribers were lost), `best_revenue_weekday`
compares weekday *averages* so a day that appears more often does not win by
default, `median_video_views` gives a breakout-resistant baseline for a typical
upload, and `watch_hours_surplus` shows how many 12-month watch hours can age
out before eligibility is at risk:

```python
from ytagent.eligibility import watch_hours_surplus
from ytagent.engagement import median_video_views
from ytagent.growth import worst_growth_window
from ytagent.revenue import best_revenue_weekday

print(worst_growth_window([500, 520, 490, 470, 480], window=2))  # (1, -50)
print(best_revenue_weekday([2.0, 1.0, 1.0, 1.0, 1.0, 3.0, 1.0, 2.0]))  # ('Saturday', 3.0)
print(median_video_views([{"views": 900}, {"views": 1_000}, {"views": 250_000}]))  # 1000.0
print(watch_hours_surplus(4_750.4))  # 750.4
```

Once a route is met, the CLI also prints the cushion:

```bash
python -m ytagent.cli 1500 4750
# Eligible for the YouTube Partner Program.
# Watch hours cushion: 750.0 above the 4,000-hour threshold
```

### Breakout hits and slow weekdays

`breakout_videos` flags uploads that reach a multiple (3x by default) of the
median view count, and `breakout_view_share` says what percentage of all views
those hits account for — a high share means the channel leans on a few videos.
`worst_revenue_weekday` is the mirror of `best_revenue_weekday`:

```python
from ytagent.engagement import breakout_videos, breakout_view_share
from ytagent.revenue import worst_revenue_weekday

videos = [
    {"title": "intro", "views": 1_000},
    {"title": "tips", "views": 1_100},
    {"title": "q&a", "views": 900},
    {"title": "viral", "views": 12_000},
]
print(breakout_videos(videos))  # [('viral', 12000)]
print(breakout_view_share(videos))  # 80.0
print(worst_revenue_weekday([2.0, 1.0, 1.5, 0.4, 1.0, 3.0, 2.5]))  # ('Thursday', 0.4)
```

### Earning percentiles, target days and best upload weekday

`revenue_percentile` gives a nearest-rank percentile of daily revenue (what a
strong or slow day earns), `days_meeting_gain` counts the days a plain list of
totals grew by at least a target, and `best_gain_weekday` names the weekday
with the highest mean gain in a daily analytics export:

```python
import pandas as pd

from ytagent.frame import best_gain_weekday
from ytagent.growth import days_meeting_gain
from ytagent.revenue import revenue_percentile

print(revenue_percentile([4.0, 1.5, 9.0, 3.0], 75))  # 4.0
print(days_meeting_gain([100, 112, 118, 140, 150], 10))  # 3

df = pd.DataFrame({
    "date": ["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05"],
    "subscribers": [100, 110, 140, 150],
    "watch_hours": [10.0, 12.0, 13.0, 20.5],
})
print(best_gain_weekday(df))  # {'weekday': 'Wednesday', 'average_gain': 30.0}
```

`longest_gain_streak` goes one step further than `days_meeting_gain` and
reports how many days *in a row* the daily gain reached a target, which is a
quick way to check whether a growth push was sustained or just a lucky spike:

```python
from ytagent.growth import longest_gain_streak

print(longest_gain_streak([100, 112, 125, 128, 140, 152], 10))  # 2
print(longest_gain_streak([10, 11, 12], 5))  # 0
```

`longest_shortfall_streak` is the mirror image: the most consecutive days the
gain fell *below* the target. A long shortfall streak usually marks the slump
worth digging into (a missed upload week, a stale thumbnail, a topic that
stopped landing):

```python
from ytagent.growth import longest_shortfall_streak

print(longest_shortfall_streak([100, 112, 115, 119, 140, 143], 10))  # 2
print(longest_shortfall_streak([0, 10, 25, 40], 10))  # 0
```

`weekend_revenue_share` reports what percentage of revenue came in on Saturdays
and Sundays. Two days out of seven is about 28.6%, so a much higher share means
the audience watches mostly at weekends and uploads should go out by Friday:

```python
from ytagent.revenue import weekend_revenue_share

print(weekend_revenue_share([1.0, 1.0, 2.0, 2.0, 2.0, 3.0, 5.0]))  # 50.0
print(weekend_revenue_share([4.0, 4.0, 2.0], start_weekday=5))  # 80.0
```

`median_like_to_comment_ratio` and `median_share_to_like_ratio` give a typical
baseline for the per-video ratio maps, so a single viral upload doesn't skew
the comparison. Videos with no comments (or no likes) are skipped:

```python
from ytagent.engagement import median_like_to_comment_ratio, median_share_to_like_ratio

videos = [
    {"title": "Setup tour", "likes": 400, "comments": 40, "shares": 20},
    {"title": "Q&A", "likes": 300, "comments": 60, "shares": 6},
    {"title": "Speed build", "likes": 900, "comments": 30, "shares": 90},
]
print(median_like_to_comment_ratio(videos))  # 10.0
print(median_share_to_like_ratio(videos))  # 5.0
```

### Revenue windows, per-view baselines and weakest upload weekday

`best_revenue_window` and `worst_revenue_window` slide a fixed-length window
over daily revenue and return `(start_day, total)` for the strongest and
weakest stretches, so a slump that straddles two calendar weeks still shows up.
`median_comments_per_thousand_views` and `median_likes_per_thousand_views` give
a typical per-video baseline (unwatched videos are skipped), and
`worst_gain_weekday` names the day with the lowest mean gain:

```python
from ytagent.engagement import (
    median_comments_per_thousand_views,
    median_likes_per_thousand_views,
)
from ytagent.revenue import best_revenue_window, worst_revenue_window

revenues = [4.0, 5.0, 0.5, 0.25, 3.0, 6.0]
print(best_revenue_window(revenues, window=2))  # (0, 9.0), ties keep the earliest window
print(worst_revenue_window(revenues, window=2))  # (2, 0.75)

videos = [
    {"likes": 40, "comments": 5, "views": 1000},
    {"likes": 120, "comments": 30, "views": 2000},
    {"likes": 10, "comments": 2, "views": 500},
]
print(median_likes_per_thousand_views(videos))  # 40.0
print(median_comments_per_thousand_views(videos))  # 5.0
```

With the same `df` as the `best_gain_weekday` example above,
`worst_gain_weekday(df)` returns `{'weekday': 'Tuesday', 'average_gain': 10.0}`
(Tuesday and Thursday tie at 10, and ties go to the earlier weekday).

### Robust baselines: sharing, earning days and weekday gains

`median_shares_per_thousand_views` completes the per-view median baselines,
`median_earning_day_revenue` gives a typical earning day that one viral payout
can't inflate, and `median_gain_by_weekday` ranks upload days by their typical
gain rather than the mean:

```python
from ytagent.engagement import median_shares_per_thousand_views
from ytagent.revenue import median_earning_day_revenue

videos = [
    {"shares": 4, "views": 1000},
    {"shares": 30, "views": 2000},
    {"shares": 1, "views": 500},
]
print(median_shares_per_thousand_views(videos))  # 4.0
print(median_earning_day_revenue([0.0, 2.0, 3.0, 40.0]))  # 3.0
```

`median_gain_by_weekday(df)` mirrors `average_gain_by_weekday(df)`, returning a
Series indexed by weekday name; pass `"new_watch_hours"` to rank by watch-hour
gains instead of subscribers.

### Typical weekday earnings and how much upload day matters

`median_revenue_by_weekday` gives each weekday's *median* daily revenue, so a
single viral Monday doesn't make every Monday look lucrative, and
`revenue_weekday_spread` is the gap in dollars per day between the best and
worst weekday averages (0.0 means upload timing hardly matters):

```python
from ytagent.revenue import median_revenue_by_weekday, revenue_weekday_spread

revenues = [2.0, 1.0, 1.0, 1.0, 4.0, 3.0, 1.0, 40.0, 1.0, 1.0, 1.0, 5.0, 3.0, 1.0, 3.0]
print(median_revenue_by_weekday(revenues)["Monday"])  # 3.0 (the mean is 15.0)
print(revenue_weekday_spread(revenues))  # 14.0
```

Comparing the two is a quick outlier check: a large spread driven by a weekday
whose median is ordinary usually means one lucky day, not a reliable pattern.

`rank_revenue_weekdays` orders every observed weekday by average revenue (best
first) for planning a full upload schedule, and `days_meeting_revenue_share`
is the percentage of days that hit a daily income goal:

```python
from ytagent.revenue import days_meeting_revenue_share, rank_revenue_weekdays

print(rank_revenue_weekdays([2.0, 1.0, 5.0]))
# [('Wednesday', 5.0), ('Monday', 2.0), ('Tuesday', 1.0)]
print(days_meeting_revenue_share([0.0, 4.0, 6.0, 10.0], 5.0))  # 50.0
```

For growth, `weekly_total_changes` compares consecutive full weeks of daily
gains, `milestones_remaining` lists every milestone still ahead, and
`engagement_rank` places one upload among the rest:

```python
from ytagent.engagement import engagement_rank
from ytagent.growth import weekly_total_changes
from ytagent.milestones import milestones_remaining

print(weekly_total_changes([10] * 7 + [15] * 7))  # [50.0]
print(milestones_remaining(750)[:2])  # [(1000, 250), (10000, 9250)]
videos = [
    {"title": "intro", "likes": 50, "comments": 10, "views": 1000},
    {"title": "tutorial", "likes": 90, "comments": 10, "views": 1000},
]
print(engagement_rank(videos, "intro"))  # (2, 2)
```

To see which weekdays carry revenue, `weekday_revenue_share` splits earnings
into a percentage per day, and `milestones_within` lists the subscriber
milestones a steady daily gain reaches inside a time horizon:

```python
from ytagent.milestones import milestones_within
from ytagent.revenue import weekday_revenue_share

shares = weekday_revenue_share([1.0, 1.0, 2.0, 2.0, 2.0, 3.0, 5.0])
print(shares["Sunday"])  # 31.25
print(milestones_within(400, 100, 100))  # [(500, 1), (1000, 6), (10000, 96)]
```

### Best and worst uploads by retention and like rate

`top_videos_by_retention` / `bottom_videos_by_retention` rank uploads by
average percentage viewed, and `top_videos_by_likes_per_thousand_views` /
`bottom_videos_by_likes_per_thousand_views` rank them by likes per 1,000
views. Each returns `(title, value)` pairs, with ties broken by title:

```python
from ytagent.engagement import (
    bottom_videos_by_likes_per_thousand_views,
    bottom_videos_by_retention,
    top_videos_by_likes_per_thousand_views,
    top_videos_by_retention,
)

videos = [
    {"title": "Tutorial", "likes": 300, "views": 10_000, "avg_view_duration_seconds": 300, "length_seconds": 600},
    {"title": "Vlog", "likes": 2_000, "views": 500_000, "avg_view_duration_seconds": 60, "length_seconds": 600},
    {"title": "Short", "likes": 90, "views": 1_500, "avg_view_duration_seconds": 50, "length_seconds": 60},
]
print(top_videos_by_retention(videos, n=1))  # [('Short', 83.3)]
print(bottom_videos_by_retention(videos, n=1))  # [('Vlog', 10.0)]
print(top_videos_by_likes_per_thousand_views(videos, n=1))  # [('Short', 60.0)]
print(bottom_videos_by_likes_per_thousand_views(videos, n=1))  # [('Vlog', 4.0)]
```

### Record days, gain/loss balance and view concentration

`new_high_days` lists the days that beat every earlier value,
`gain_to_loss_ratio` compares total daily gains with total daily losses
(`None` when nothing was lost), `view_gini` scores how unevenly views are
spread across uploads, and `gain_share_by_weekday` shows which weekdays the
growth actually came from:

```python
from ytagent.engagement import view_gini
from ytagent.growth import gain_to_loss_ratio, new_high_days

subscribers = [100, 120, 115, 130, 130, 150]
print(new_high_days(subscribers))       # [1, 3, 5]
print(gain_to_loss_ratio(subscribers))  # 11.0
print(view_gini([{"views": 0}, {"views": 0}, {"views": 0}, {"views": 1000}]))  # 0.75
```

### Record droughts, slow milestones and threshold dates

`longest_record_drought` measures the longest stretch without a new
subscriber high, `slowest_milestone_gap` names the milestone that took the
longest after the previous one, `first_shorts_threshold_day` finds the day the
rolling 90-day Shorts views first cleared 10M, and
`bottom_videos_by_shares_per_thousand_views` lists the uploads viewers pass on
least. For pandas exports, `first_date_reaching` dates when a cumulative
column first hit a value:

```python
from ytagent.engagement import bottom_videos_by_shares_per_thousand_views
from ytagent.growth import longest_record_drought
from ytagent.milestones import slowest_milestone_gap
from ytagent.shorts import first_shorts_threshold_day

print(longest_record_drought([100, 120, 115, 110, 130, 125]))  # 2
print(slowest_milestone_gap([90, 120, 200, 300, 480, 510, 1020]))  # (500, 4)
print(first_shorts_threshold_day([2_000_000, 3_000_000, 4_000_000, 1_500_000]))  # 3
videos = [
    {"title": "Viral", "shares": 500, "views": 500_000},
    {"title": "Guide", "shares": 60, "views": 2_000},
]
print(bottom_videos_by_shares_per_thousand_views(videos, n=1))  # [('Viral', 1.0)]
```

```python
from ytagent.frame import first_date_reaching

first_date_reaching(df, 1_000)  # Timestamp of the 1K-subscriber day, or None
first_date_reaching(df, 4_000, "watch_hours")
```

### Fast milestones and the size of good and bad days

`fastest_milestone_gap` is the counterpart of `slowest_milestone_gap`: it
names the milestone reached soonest after the previous one. To see whether
growth is driven by big wins or held back by big setbacks,
`average_up_day_gain` averages only the growing days and
`average_down_day_loss` averages only the drops (as a positive number):

```python
from ytagent.growth import average_down_day_loss, average_up_day_gain
from ytagent.milestones import fastest_milestone_gap

print(fastest_milestone_gap([90, 120, 200, 300, 480, 510, 1020]))  # (1000, 1)

subscribers = [100, 130, 120, 150, 140, 140]
print(average_up_day_gain(subscribers))    # 30.0
print(average_down_day_loss(subscribers))  # 10.0
```

### Typical milestone pace and record-setting runs

`average_milestone_gap` gives the mean days between consecutive milestones,
sitting between `fastest_milestone_gap` and `slowest_milestone_gap`.
`longest_new_high_streak` counts the longest run of back-to-back days that
each beat the previous all-time high:

```python
from ytagent.growth import longest_new_high_streak
from ytagent.milestones import average_milestone_gap

print(average_milestone_gap([90, 120, 200, 300, 480, 510, 1020]))  # 2.5
print(longest_new_high_streak([100, 120, 130, 125, 140, 150, 160]))  # 3
```

### Revenue slides, recovery time and holding the Shorts bar

`longest_falling_revenue_streak` mirrors `longest_rising_revenue_streak` and
finds the longest run of daily earnings drops, `underwater_day_share` reports
how often subscribers sat below their previous peak, and
`days_above_shorts_threshold` counts the days the rolling 90-day Shorts total
stayed at or above the bar (it can slip back once a viral spike ages out):

```python
from ytagent.growth import underwater_day_share
from ytagent.revenue import longest_falling_revenue_streak
from ytagent.shorts import days_above_shorts_threshold

print(longest_falling_revenue_streak([5.0, 4.0, 3.0, 3.5, 2.0]))  # 2
print(underwater_day_share([100, 120, 110, 115, 130]))  # 50.0
print(days_above_shorts_threshold([60, 50, 0, 0], threshold=100))  # 3
```

### Losing and regaining the Shorts bar, revenue jumps and milestone dates

`shorts_threshold_loss_days` and `shorts_threshold_regain_days` mark the days
the rolling 90-day Shorts total dropped below or climbed back to the bar, and
`longest_shorts_threshold_streak` gives the longest unbroken stretch above it.
`largest_revenue_jump` finds the day with the biggest earnings increase,
`median_up_day_gain` gives a spike-resistant size for a typical growing day,
and `milestone_dates_within` turns reachable milestones into calendar dates:

```python
import datetime

from ytagent.growth import median_up_day_gain
from ytagent.milestones import milestone_dates_within
from ytagent.revenue import largest_revenue_jump
from ytagent.shorts import (
    longest_shorts_threshold_streak,
    shorts_threshold_loss_days,
    shorts_threshold_regain_days,
)

views = [100] + [0] * 90 + [100] + [0] * 3
print(shorts_threshold_loss_days(views, threshold=100))       # [90]
print(shorts_threshold_regain_days(views, threshold=100))     # [91]
print(longest_shorts_threshold_streak(views, threshold=100))  # 90
print(largest_revenue_jump([2.0, 2.5, 9.0, 3.0]))  # (2, 6.5)
print(median_up_day_gain([100, 105, 111, 211, 216]))  # 5.5
print(milestone_dates_within(900, 50, 365, today=datetime.date(2026, 1, 1)))
# [(1000, datetime.date(2026, 1, 3)), (10000, datetime.date(2026, 7, 2))]
```

### Revenue drops, losing days and missed targets

`largest_revenue_drop` finds the day with the sharpest earnings fall and
`median_down_day_loss` gives a spike-resistant size for a typical losing day.
`days_since_last_milestone` shows how long it has been since the last
milestone, `shorts_threshold_day_share` gives the percentage of days the
rolling 90-day Shorts total met the bar, and `days_missing_target` lists each
day that fell short of a daily gain goal along with the shortfall:

```python
from ytagent.growth import median_down_day_loss
from ytagent.milestones import days_since_last_milestone
from ytagent.revenue import largest_revenue_drop
from ytagent.shorts import shorts_threshold_day_share

print(largest_revenue_drop([2.0, 9.0, 3.0, 2.5]))  # (2, 6.0)
print(median_down_day_loss([100, 98, 96, 46, 44]))  # 2.0
print(days_since_last_milestone([90, 120, 200, 480, 510, 530, 560]))  # 2
print(shorts_threshold_day_share([60, 50, 0, 0], threshold=100))  # 75.0
```

## Command line

```bash
python -m ytagent.cli 710 2500 --subs-per-day 22.5 --hours-per-day 40
# Not yet eligible.
# Subscribers: 71.0% (290 needed)
# Watch hours: 62.5% (1500.0 needed)
# Estimated days: 38
# Bottleneck: watch hours
```

When daily growth rates are given, the report ends with a `Bottleneck` line
naming the requirement that will be met last (from
`ytagent.progress.limiting_requirement`), so you know whether to focus on
subscribers or watch hours.

```bash
python -m ytagent.cli 1500 4200 --daily-views 2000 --rpm 3 --monetized-share 0.6
# Eligible for the YouTube Partner Program.
# Projected 30-day revenue: $108.00

python -m ytagent.cli 1200 100 --shorts-views 8000000 --shorts-views-per-day 100000
# ...
# Shorts route: 2,000,000 more Shorts views needed
# Shorts route ETA: 20 days

python -m ytagent.cli 1500 4200 --revenue-target 500 --earned 320 --days-left 9
# Eligible for the YouTube Partner Program.
# Revenue target: $20.00/day needed over 9 days

python -m ytagent.cli 710 2500 --deadline 60
# ...
# To qualify in 60 days: 4.83 subs/day, 25.0 watch hours/day

python -m ytagent.cli 750 2500 --all-milestones
# ...
# Milestone 1,000: 250 subscribers to go
# Milestone 10,000: 9,250 subscribers to go

python -m ytagent.cli 750 2500 --milestone-deadline 10
# ...
# To reach 1,000 in 10 days: 25.00 subs/day

python -m ytagent.cli 1200 100 --shorts-views 4000000 --shorts-deadline 30
# ...
# Shorts views to reach 10M in 30 days: 200,000/day
```

## Running tests

```bash
pip install -r requirements.txt
python -m pytest -q
```
