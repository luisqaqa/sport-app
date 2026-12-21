import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.analytics import (
    engagement_segments,
    participation_summary,
    return_rate,
    weekly_minutes,
)


def test_weekly_minutes_groups_by_monday_and_fills_gaps():
    # 2026-12-14 is a Monday; 2026-12-20 (Sunday) is the same week.
    logs = [("2026-12-14", 30), ("2026-12-20", 45), ("2026-12-28", 60)]
    assert weekly_minutes(logs) == [
        ("2026-12-14", 75),
        ("2026-12-21", 0),
        ("2026-12-28", 60),
    ]


def test_weekly_minutes_empty():
    assert weekly_minutes([]) == []


def test_return_rate_counts_distinct_days_only():
    logs = [
        (1, "2026-12-14"),
        (1, "2026-12-14"),  # same day again: not a return
        (2, "2026-12-14"),
        (2, "2026-12-16"),  # different day: returning
    ]
    result = return_rate(logs)
    assert result == {"active": 2, "returning": 1, "rate": 0.5}


def test_return_rate_no_logs_has_no_rate():
    assert return_rate([]) == {"active": 0, "returning": 0, "rate": None}


def test_engagement_segments_include_never_started():
    logs = [(2, "2026-12-14"), (3, "2026-12-14"), (3, "2026-12-15"),
            (4, "2026-12-14"), (4, "2026-12-15"), (4, "2026-12-16"),
            (4, "2026-12-17")]
    assert engagement_segments([1, 2, 3, 4], logs) == [
        ("未開始", 1),
        ("1 日", 1),
        ("2–3 日", 1),
        ("4 日或以上", 1),
    ]


def test_participation_summary():
    logs = [(1, "2026-12-14", 30), (1, "2026-12-21", 60),
            (2, "2026-12-14", 30)]
    summary = participation_summary([1, 2, 3], logs)
    assert summary["participants"] == 3
    assert summary["active"] == 2
    assert summary["returning"] == 1
    assert summary["return_rate"] == 0.5
    assert summary["activation_rate"] == 2 / 3
    assert summary["total_minutes"] == 120
    assert summary["minutes_per_active"] == 60
    assert summary["weekly_minutes"] == [
        ("2026-12-14", 60),
        ("2026-12-21", 60),
    ]
