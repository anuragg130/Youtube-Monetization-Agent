import pytest

from ytagent.cli import build_report, main


def test_report_for_eligible_channel():
    assert build_report(1500, 4200) == "Eligible for the YouTube Partner Program."


def test_report_includes_gap_and_estimate():
    report = build_report(710, 2500, subs_per_day=22.5, hours_per_day=40)
    assert "290 needed" in report
    assert "Estimated days: 38" in report


def test_report_handles_stalled_growth():
    assert "never" in build_report(500, 100, subs_per_day=5, hours_per_day=0)


def test_main_prints_report(capsys):
    assert main(["900", "4000"]) == 0
    assert "100 needed" in capsys.readouterr().out


def test_main_prints_revenue_projection(capsys):
    assert main(["1500", "4200", "--daily-views", "2000", "--rpm", "3", "--monetized-share", "0.6"]) == 0
    assert "Projected 30-day revenue: $108.00" in capsys.readouterr().out


def test_main_omits_revenue_without_daily_views(capsys):
    main(["1500", "4200"])
    assert "Projected" not in capsys.readouterr().out


def test_main_reports_shorts_route(capsys):
    from ytagent.cli import main

    assert main(["1200", "100", "--shorts-views", "8000000"]) == 0
    assert "Shorts route: 2,000,000 more Shorts views needed" in capsys.readouterr().out
    main(["1200", "100", "--shorts-views", "10000000"])
    assert "Shorts route: eligible" in capsys.readouterr().out


def test_main_prints_next_milestone_with_eta(capsys):
    main(["750", "100", "--subs-per-day", "20", "--milestone"])
    assert "Next milestone: 1,000 subscribers (50.0%, ~13 days)" in capsys.readouterr().out


def test_main_omits_milestone_by_default(capsys):
    main(["750", "100"])
    assert "Next milestone" not in capsys.readouterr().out


def test_main_reports_shorts_eta(capsys):
    main(["1200", "100", "--shorts-views", "8000000", "--shorts-views-per-day", "100000"])
    assert "Shorts route ETA: 20 days" in capsys.readouterr().out


def test_main_shorts_eta_never_without_sub_growth(capsys):
    main(["900", "100", "--shorts-views", "8000000", "--shorts-views-per-day", "100000"])
    assert "Shorts route ETA: never at current rates" in capsys.readouterr().out


def test_main_reports_daily_revenue_pace(capsys):
    main(["1500", "4200", "--revenue-target", "500", "--earned", "320", "--days-left", "9"])
    assert "Revenue target: $20.00/day needed over 9 days" in capsys.readouterr().out


def test_main_reports_revenue_target_reached(capsys):
    main(["1500", "4200", "--revenue-target", "100", "--earned", "150"])
    assert "Revenue target: reached" in capsys.readouterr().out


def test_main_reports_shorts_pace(capsys):
    main(["1200", "100", "--shorts-views", "5000000"])
    assert "Shorts 90-day pace: 0.50x (below sustaining pace)" in capsys.readouterr().out
    main(["1200", "100", "--shorts-views", "12000000"])
    assert "Shorts 90-day pace: 1.20x (sustaining)" in capsys.readouterr().out


def test_deadline_prints_required_pace(capsys):
    assert main(["710", "2500", "--deadline", "60"]) == 0
    assert "To qualify in 60 days: 4.83 subs/day, 25.0 watch hours/day" in capsys.readouterr().out


def test_deadline_skipped_when_already_eligible(capsys):
    main(["1500", "4200", "--deadline", "30"])
    assert "To qualify" not in capsys.readouterr().out


def test_deadline_must_be_positive():
    with pytest.raises(SystemExit):
        main(["710", "2500", "--deadline", "0"])


def test_shorts_deadline_prints_daily_views_needed(capsys):
    main(["1200", "100", "--shorts-views", "4000000", "--shorts-deadline", "30"])
    assert "Shorts views to reach 10M in 30 days: 200,000/day" in capsys.readouterr().out


def test_shorts_deadline_skipped_when_shorts_eligible(capsys):
    main(["1200", "100", "--shorts-views", "12000000", "--shorts-deadline", "30"])
    assert "to reach 10M" not in capsys.readouterr().out


def test_shorts_deadline_must_be_positive():
    with pytest.raises(SystemExit):
        main(["1200", "100", "--shorts-views", "4000000", "--shorts-deadline", "0"])


def test_main_reports_rpm_needed_for_monthly_goal(capsys):
    assert main(["1500", "4200", "--daily-views", "2000", "--rpm", "3", "--monthly-goal", "300"]) == 0
    out = capsys.readouterr().out
    assert "RPM needed for $300.00/month: $5.00 (needs more views or higher RPM)" in out
    main(["1500", "4200", "--daily-views", "2000", "--rpm", "6", "--monthly-goal", "300"])
    assert "(on track)" in capsys.readouterr().out


def test_monthly_goal_requires_daily_views():
    with pytest.raises(SystemExit):
        main(["1500", "4200", "--monthly-goal", "300"])


def test_main_prints_subscribers_left_to_milestone(capsys):
    main(["7500", "100", "--milestone"])
    assert "Subscribers to go: 2,500" in capsys.readouterr().out


def test_main_skips_subscribers_left_when_all_reached(capsys):
    main(["20000000", "5000", "--milestone"])
    out = capsys.readouterr().out
    assert "all milestones reached" in out
    assert "Subscribers to go" not in out


def test_main_reports_watch_hours_cushion_when_eligible(capsys):
    main(["1500", "4750"])
    assert "Watch hours cushion: 750.0 above the 4,000-hour threshold" in capsys.readouterr().out
    main(["900", "4750"])
    assert "cushion" not in capsys.readouterr().out


def test_main_reports_subscriber_cushion_when_eligible(capsys):
    main(["1500", "4750"])
    assert "Subscriber cushion: 500 above the 1,000-subscriber threshold" in capsys.readouterr().out
    main(["1500", "3000"])
    assert "Subscriber cushion" not in capsys.readouterr().out


def test_main_reports_shorts_cushion(capsys):
    main(["1200", "100", "--shorts-views", "12500000"])
    assert "Shorts route: eligible (2,500,000 views of cushion)" in capsys.readouterr().out


@pytest.mark.parametrize(
    "extra",
    [
        ["--daily-views", "100", "--monetized-share", "1.5"],
        ["--daily-views", "100", "--rpm", "-1"],
        ["--revenue-target", "100", "--days-left", "0"],
        ["--revenue-target", "100", "--earned", "-5"],
    ],
)
def test_main_rejects_invalid_revenue_options(extra, capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["900", "100", *extra])
    assert excinfo.value.code == 2
    assert "must be" in capsys.readouterr().err


def test_main_lists_all_remaining_milestones(capsys):
    assert main(["750", "2500", "--all-milestones"]) == 0
    out = capsys.readouterr().out
    assert "Milestone 1,000: 250 subscribers to go" in out
    assert "Milestone 10,000,000: 9,999,250 subscribers to go" in out


def test_main_all_milestones_when_none_left(capsys):
    assert main(["10000000", "5000", "--all-milestones"]) == 0
    assert "Remaining milestones: none" in capsys.readouterr().out


@pytest.mark.parametrize(
    "subscribers, shorts_views, expected",
    [
        ("800", "12000000", "Shorts route: 200 more subscribers needed"),
        ("1200", "8000000", "Shorts route: 2,000,000 more Shorts views needed"),
        ("800", "8000000", "Shorts route: 2,000,000 more Shorts views and 200 more subscribers needed"),
    ],
)
def test_main_shorts_route_lists_only_unmet_requirements(subscribers, shorts_views, expected, capsys):
    main([subscribers, "100", "--shorts-views", shorts_views])
    assert expected in capsys.readouterr().out.splitlines()


def test_report_names_the_bottleneck():
    # 290 subs at 22.5/day takes 13 days; 1,500 hours at 40/day takes 38.
    assert "Bottleneck: watch hours" in build_report(710, 2500, subs_per_day=22.5, hours_per_day=40)
    assert "Bottleneck: subscribers" in build_report(710, 3990, subs_per_day=1, hours_per_day=40)


def test_report_omits_bottleneck_without_rates():
    assert "Bottleneck" not in build_report(710, 2500)


def test_main_reports_milestone_deadline_pace(capsys):
    assert main(["750", "2500", "--milestone-deadline", "10"]) == 0
    assert "To reach 1,000 in 10 days: 25.00 subs/day" in capsys.readouterr().out


def test_main_milestone_deadline_when_all_reached(capsys):
    main(["10000000", "5000", "--milestone-deadline", "30"])
    assert "Milestone pace: all milestones reached" in capsys.readouterr().out


def test_main_rejects_non_positive_milestone_deadline():
    with pytest.raises(SystemExit):
        main(["750", "2500", "--milestone-deadline", "0"])
