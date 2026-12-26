"""Command-line report of a channel's YouTube Partner Program readiness.

Example::

    python -m ytagent.cli 710 2500 --subs-per-day 22.5 --hours-per-day 40
    python -m ytagent.cli 710 2500 --deadline 60
    python -m ytagent.cli 1200 100 --shorts-views 4000000 --shorts-deadline 30
    python -m ytagent.cli 1500 4200 --daily-views 2000 --monthly-goal 300
    python -m ytagent.cli 750 2500 --all-milestones
    python -m ytagent.cli 750 2500 --milestone-deadline 10
"""
import argparse
from typing import List, Optional

from ytagent.eligibility import is_eligible, subscriber_surplus, watch_hours_surplus
from ytagent.milestones import (
    days_to_next_milestone,
    milestone_progress,
    milestones_remaining,
    subs_per_day_for_next_milestone,
    subscribers_to_next_milestone,
)
from ytagent.progress import (
    days_to_eligibility,
    eligibility_gap,
    limiting_requirement,
    progress_percent,
    required_daily_growth,
)
from ytagent.revenue import daily_revenue_needed, project_monthly_revenue, rpm_needed_for_target
from ytagent.shorts import (
    days_to_shorts_eligibility,
    is_shorts_eligible,
    shorts_gap,
    shorts_pace_ratio,
    shorts_views_needed_per_day,
    shorts_views_surplus,
)


def build_report(subscribers: int, watch_hours: float, subs_per_day: float = 0.0, hours_per_day: float = 0.0) -> str:
    """Return a short multi-line readiness report for the given metrics."""
    if is_eligible(subscribers, watch_hours):
        return "Eligible for the YouTube Partner Program."
    gap = eligibility_gap(subscribers, watch_hours)
    pct = progress_percent(subscribers, watch_hours)
    lines = [
        "Not yet eligible.",
        f"Subscribers: {pct['subscribers']}% ({gap['subscribers_needed']} needed)",
        f"Watch hours: {pct['watch_hours']}% ({gap['watch_hours_needed']} needed)",
    ]
    if subs_per_day or hours_per_day:
        days = days_to_eligibility(subscribers, watch_hours, subs_per_day, hours_per_day)
        lines.append("Estimated days: never at current rates" if days is None else f"Estimated days: {days}")
        bottleneck = limiting_requirement(subscribers, watch_hours, subs_per_day, hours_per_day)
        labels = {"subscribers": "subscribers", "watch_hours": "watch hours", "both": "subscribers and watch hours"}
        if bottleneck is not None:
            lines.append(f"Bottleneck: {labels[bottleneck]}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Check YPP monetization readiness.")
    parser.add_argument("subscribers", type=int)
    parser.add_argument("watch_hours", type=float, help="public watch hours in the last 12 months")
    parser.add_argument("--subs-per-day", type=float, default=0.0)
    parser.add_argument("--hours-per-day", type=float, default=0.0)
    parser.add_argument("--daily-views", type=float, help="average daily views for a revenue projection")
    parser.add_argument("--rpm", type=float, default=2.0, help="revenue per 1,000 monetized views")
    parser.add_argument("--monetized-share", type=float, default=1.0)
    parser.add_argument(
        "--monthly-goal",
        type=float,
        metavar="DOLLARS",
        help="with --daily-views, show the RPM needed to earn DOLLARS over 30 days",
    )
    parser.add_argument("--shorts-views", type=int, help="public Shorts views in the last 90 days")
    parser.add_argument(
        "--shorts-views-per-day", type=float, default=0.0, help="daily Shorts views, for a Shorts-route ETA"
    )
    parser.add_argument(
        "--shorts-deadline",
        type=int,
        metavar="DAYS",
        help="with --shorts-views, show the daily Shorts views needed to reach 10M within DAYS",
    )
    parser.add_argument("--milestone", action="store_true", help="also report the next subscriber milestone")
    parser.add_argument(
        "--all-milestones", action="store_true", help="list every remaining milestone and the subscribers needed"
    )
    parser.add_argument(
        "--milestone-deadline",
        type=int,
        metavar="DAYS",
        help="show the daily subscriber gain needed to reach the next milestone within DAYS",
    )
    parser.add_argument("--revenue-target", type=float, help="monthly revenue goal, for a daily pace check")
    parser.add_argument("--earned", type=float, default=0.0, help="revenue earned so far this month")
    parser.add_argument("--days-left", type=int, default=30, help="days remaining in the month")
    parser.add_argument(
        "--deadline", type=int, metavar="DAYS", help="show the daily growth needed to qualify within DAYS"
    )
    args = parser.parse_args(argv)
    if args.deadline is not None and args.deadline < 1:
        parser.error("--deadline must be at least 1")
    if args.monthly_goal is not None and args.daily_views is None:
        parser.error("--monthly-goal requires --daily-views")
    if args.milestone_deadline is not None and args.milestone_deadline < 1:
        parser.error("--milestone-deadline must be at least 1")
    if args.shorts_deadline is not None and args.shorts_deadline < 1:
        parser.error("--shorts-deadline must be at least 1")
    if not 0 <= args.monetized_share <= 1:
        parser.error("--monetized-share must be between 0 and 1")
    if args.rpm < 0:
        parser.error("--rpm must be non-negative")
    if args.revenue_target is not None:
        if args.days_left < 1:
            parser.error("--days-left must be at least 1")
        if args.earned < 0:
            parser.error("--earned must be non-negative")
    print(build_report(args.subscribers, args.watch_hours, args.subs_per_day, args.hours_per_day))
    if is_eligible(args.subscribers, args.watch_hours):
        print(f"Watch hours cushion: {watch_hours_surplus(args.watch_hours):,.1f} above the 4,000-hour threshold")
        print(f"Subscriber cushion: {subscriber_surplus(args.subscribers):,} above the 1,000-subscriber threshold")
    if args.deadline is not None and not is_eligible(args.subscribers, args.watch_hours):
        pace = required_daily_growth(args.subscribers, args.watch_hours, args.deadline)
        print(
            f"To qualify in {args.deadline} days: {pace['subs_per_day']} subs/day, "
            f"{pace['watch_hours_per_day']} watch hours/day"
        )
    if args.shorts_views is not None:
        if is_shorts_eligible(args.subscribers, args.shorts_views):
            surplus = shorts_views_surplus(args.shorts_views)
            print(f"Shorts route: eligible ({surplus:,} views of cushion)")
        else:
            gap = shorts_gap(args.subscribers, args.shorts_views)
            missing = []
            if gap["shorts_views_needed"]:
                missing.append(f"{gap['shorts_views_needed']:,} more Shorts views")
            if gap["subscribers_needed"]:
                missing.append(f"{gap['subscribers_needed']:,} more subscribers")
            print(f"Shorts route: {' and '.join(missing)} needed")
            if args.shorts_views_per_day:
                days = days_to_shorts_eligibility(
                    args.subscribers, args.shorts_views, args.subs_per_day, args.shorts_views_per_day
                )
                print("Shorts route ETA: never at current rates" if days is None else f"Shorts route ETA: {days} days")
            if args.shorts_deadline is not None:
                per_day = shorts_views_needed_per_day(args.shorts_views, args.shorts_deadline)
                print(f"Shorts views to reach 10M in {args.shorts_deadline} days: {per_day:,}/day")
        ratio = shorts_pace_ratio(args.shorts_views)
        status = "sustaining" if ratio >= 1 else "below sustaining pace"
        print(f"Shorts 90-day pace: {ratio:.2f}x ({status})")
    if args.milestone:
        target, pct = milestone_progress(args.subscribers)
        if target is None:
            print("Next milestone: all milestones reached")
        else:
            days = days_to_next_milestone(args.subscribers, args.subs_per_day)
            eta = "" if days is None else f", ~{days} days"
            print(f"Next milestone: {target:,} subscribers ({pct}%{eta})")
            print(f"Subscribers to go: {subscribers_to_next_milestone(args.subscribers):,}")
    if args.milestone_deadline is not None:
        pace = subs_per_day_for_next_milestone(args.subscribers, args.milestone_deadline)
        if pace is None:
            print("Milestone pace: all milestones reached")
        else:
            target = subscribers_to_next_milestone(args.subscribers) + args.subscribers
            print(f"To reach {target:,} in {args.milestone_deadline} days: {pace:,.2f} subs/day")
    if args.all_milestones:
        remaining = milestones_remaining(args.subscribers)
        if not remaining:
            print("Remaining milestones: none")
        for target, needed in remaining:
            print(f"Milestone {target:,}: {needed:,} subscribers to go")
    if args.daily_views is not None:
        monthly = project_monthly_revenue(args.daily_views, args.rpm, args.monetized_share)
        print(f"Projected 30-day revenue: ${monthly:.2f}")
        if args.monthly_goal is not None:
            monetized_views = int(args.daily_views * 30 * args.monetized_share)
            if monetized_views <= 0:
                print("RPM needed for goal: no monetized views")
            else:
                needed_rpm = rpm_needed_for_target(args.monthly_goal, monetized_views)
                verdict = "on track" if args.rpm >= needed_rpm else "needs more views or higher RPM"
                print(f"RPM needed for ${args.monthly_goal:,.2f}/month: ${needed_rpm:.2f} ({verdict})")
    if args.revenue_target is not None:
        needed = daily_revenue_needed(args.revenue_target, args.earned, args.days_left)
        if needed == 0:
            print("Revenue target: reached")
        else:
            print(f"Revenue target: ${needed:.2f}/day needed over {args.days_left} days")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
