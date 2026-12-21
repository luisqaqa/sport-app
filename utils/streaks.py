"""Duolingo-style exercise streaks: consecutive days with activity."""
from datetime import date, timedelta


def streaks(dates, today=None):
    """Return (current_streak, longest_streak) from activity dates.

    Current streak counts back from today, or yesterday if today has
    no activity yet (streak not broken until the day ends).
    """
    days = sorted({d if isinstance(d, date) else date.fromisoformat(str(d)[:10])
                   for d in dates if d})
    if not days:
        return 0, 0
    longest = run = 1
    for prev, cur in zip(days, days[1:]):
        run = run + 1 if cur - prev == timedelta(days=1) else 1
        longest = max(longest, run)
    today = today or date.today()
    current = 0
    cursor = today if today in days else today - timedelta(days=1)
    day_set = set(days)
    while cursor in day_set:
        current += 1
        cursor -= timedelta(days=1)
    return current, longest


def streak_message(current):
    if current >= 30:
        return f"🔥 連續 {current} 日運動，勁到爆！"
    if current >= 7:
        return f"🔥 連續 {current} 日運動，唔好斷呀！"
    if current >= 2:
        return f"🔥 連續 {current} 日運動，keep 住！"
    if current == 1:
        return "🔥 今日做咗運動，連續紀錄開始咗！"
    return "今日未做運動，做返少少保住連續紀錄啦！"
