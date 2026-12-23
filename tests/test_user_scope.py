import sqlite3

from data.database import (
    get_activity_log_rows,
    get_participant_id,
    log_activity,
    save_signup,
)
from utils.exercise_calendar import month_grid
from utils.streaks import streaks
from utils.user_scope import log_dates_for_participant


def _set_log_dates(db, email, dates):
    conn = sqlite3.connect(db)
    pid = conn.execute("SELECT id FROM participants WHERE email = ?", (email,)).fetchone()[0]
    conn.execute("DELETE FROM activity_logs WHERE participant_id = ?", (pid,))
    for day in dates:
        conn.execute(
            "INSERT INTO activity_logs (participant_id, activity, minutes, log_date) "
            "VALUES (?, ?, ?, ?)",
            (pid, "晨跑小組", 30, day),
        )
    conn.commit()
    conn.close()
    return pid


def test_log_rows_and_dates_are_scoped_to_one_participant(tmp_path):
    db = str(tmp_path / "scope.db")
    save_signup("甲", "a@example.com", "晨跑小組", db_path=db)
    save_signup("乙", "b@example.com", "晨跑小組", db_path=db)
    log_activity("a@example.com", "晨跑小組", 30, db_path=db)
    log_activity("b@example.com", "晨跑小組", 45, db_path=db)

    pid_a = get_participant_id("a@example.com", db_path=db)
    pid_b = get_participant_id("b@example.com", db_path=db)
    _set_log_dates(db, "a@example.com", ["2026-12-18", "2026-12-19", "2026-12-20"])
    _set_log_dates(db, "b@example.com", ["2026-12-01"])

    rows_a = get_activity_log_rows(db_path=db, participant_id=pid_a)
    rows_b = get_activity_log_rows(db_path=db, participant_id=pid_b)
    all_rows = get_activity_log_rows(db_path=db)

    assert {row[0] for row in rows_a} == {pid_a}
    assert {row[0] for row in rows_b} == {pid_b}
    assert len(all_rows) == 4

    dates_a = log_dates_for_participant(all_rows, pid_a)
    dates_b = log_dates_for_participant(all_rows, pid_b)
    assert dates_a == ["2026-12-18", "2026-12-19", "2026-12-20"]
    assert dates_b == ["2026-12-01"]
    assert log_dates_for_participant(all_rows, None) == []


def test_streak_and_calendar_do_not_mix_users(tmp_path):
    db = str(tmp_path / "scope.db")
    save_signup("甲", "a@example.com", "晨跑小組", db_path=db)
    save_signup("乙", "b@example.com", "晨跑小組", db_path=db)
    log_activity("a@example.com", "晨跑小組", 30, db_path=db)
    log_activity("b@example.com", "晨跑小組", 45, db_path=db)
    pid_a = _set_log_dates(db, "a@example.com", ["2026-12-18", "2026-12-19", "2026-12-20"])
    pid_b = _set_log_dates(db, "b@example.com", ["2026-12-20"])

    all_rows = get_activity_log_rows(db_path=db)
    today = __import__("datetime").date(2026, 12, 20)

    streak_a = streaks(log_dates_for_participant(all_rows, pid_a), today)
    streak_b = streaks(log_dates_for_participant(all_rows, pid_b), today)
    mixed = streaks([row[1] for row in all_rows], today)

    assert streak_a == (3, 3)
    assert streak_b == (1, 1)
    assert mixed[0] == 3  # mixed dates would hide that user B only has one day

    grid_b = month_grid(2026, 12, log_dates_for_participant(all_rows, pid_b))
    active_b = {day for week in grid_b for day, active in week if active}
    assert active_b == {20}
    assert 18 not in active_b
    assert 19 not in active_b
