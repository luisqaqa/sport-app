"""Participation analytics computed from real signup / log records.

Definitions (kept explicit so the numbers can be explained in an interview):
- Weekly trend: total logged minutes per calendar week, weeks starting
  Monday. Weeks with no records between the first and last week are
  shown as 0 rather than skipped, so gaps stay visible.
- Returning participant: logged activity on at least two *different*
  days. Several logs on the same day count once.
- Return rate: returning participants / participants with at least
  one log. ``None`` when nobody has logged yet (no denominator).
- Engagement segments: participants grouped by how many distinct
  days they have logged: 0 (signed up, not started), 1, 2-3, 4+.
"""
from collections import defaultdict
from datetime import date, timedelta


def _as_date(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def weekly_minutes(logs):
    """Return [(week_start_iso, total_minutes), ...] sorted by week.

    ``logs`` is an iterable of (log_date, minutes) pairs.
    """
    totals = defaultdict(int)
    for log_date, minutes in logs:
        day = _as_date(log_date)
        monday = day - timedelta(days=day.weekday())
        totals[monday] += int(minutes)
    if not totals:
        return []
    weeks = []
    current, last = min(totals), max(totals)
    while current <= last:
        weeks.append((current.isoformat(), totals.get(current, 0)))
        current += timedelta(days=7)
    return weeks


def _log_days_by_participant(logs):
    """Map participant_id -> set of distinct log dates.

    ``logs`` is an iterable of (participant_id, log_date) pairs.
    """
    days = defaultdict(set)
    for participant_id, log_date in logs:
        days[participant_id].add(_as_date(log_date))
    return days


def return_rate(logs):
    """Share of active participants who came back on another day.

    Returns {"active": int, "returning": int, "rate": float | None}.
    """
    days = _log_days_by_participant(logs)
    active = len(days)
    returning = sum(1 for dates in days.values() if len(dates) >= 2)
    return {
        "active": active,
        "returning": returning,
        "rate": (returning / active) if active else None,
    }


SEGMENTS = ("未開始", "1 日", "2–3 日", "4 日或以上")


def engagement_segments(participant_ids, logs):
    """Count participants per engagement segment, in SEGMENTS order.

    Every id in ``participant_ids`` is counted exactly once, including
    people who signed up but never logged (the "未開始" segment).
    """
    days = _log_days_by_participant(logs)
    counts = dict.fromkeys(SEGMENTS, 0)
    for participant_id in participant_ids:
        n = len(days.get(participant_id, ()))
        if n == 0:
            counts["未開始"] += 1
        elif n == 1:
            counts["1 日"] += 1
        elif n <= 3:
            counts["2–3 日"] += 1
        else:
            counts["4 日或以上"] += 1
    return [(label, counts[label]) for label in SEGMENTS]


def participation_summary(participant_ids, logs):
    """Headline numbers for the analytics section.

    ``logs`` is an iterable of (participant_id, log_date, minutes).
    """
    logs = list(logs)
    participant_ids = list(participant_ids)
    ret = return_rate([(pid, day) for pid, day, _ in logs])
    total_minutes = sum(int(minutes) for _, _, minutes in logs)
    return {
        "participants": len(participant_ids),
        "active": ret["active"],
        "returning": ret["returning"],
        "return_rate": ret["rate"],
        "activation_rate": (
            ret["active"] / len(participant_ids) if participant_ids else None
        ),
        "total_minutes": total_minutes,
        "minutes_per_active": (
            total_minutes / ret["active"] if ret["active"] else None
        ),
        "weekly_minutes": weekly_minutes(
            [(day, minutes) for _, day, minutes in logs]
        ),
        "segments": engagement_segments(
            participant_ids, [(pid, day) for pid, day, _ in logs]
        ),
    }
