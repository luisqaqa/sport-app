from datetime import date
from utils.streaks import streaks, streak_message

TODAY = date(2026, 12, 20)

def test_current_and_longest():
    dates = ["2026-12-18", "2026-12-19", "2026-12-20", "2026-12-10"]
    assert streaks(dates, TODAY) == (3, 3)

def test_today_missing_not_broken_yet():
    assert streaks(["2026-12-18", "2026-12-19"], TODAY)[0] == 2

def test_broken_streak():
    assert streaks(["2026-12-15", "2026-12-16"], TODAY) == (0, 2)

def test_empty_and_duplicates():
    assert streaks([], TODAY) == (0, 0)
    assert streaks(["2026-12-20", "2026-12-20"], TODAY) == (1, 1)

def test_message():
    assert "連續 7 日" in streak_message(7)
