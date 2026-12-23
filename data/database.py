"""SQLite persistence for signups and activity logs."""
import os
import sqlite3
from datetime import datetime, timezone

from data.activities import COMMON_ACTIVITIES

DB_PATH = os.environ.get(
    "SPORT_APP_DB",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sport_app.db"),
)


def _connect(db_path=None):
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=None):
    with _connect(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS participants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            );
            CREATE TABLE IF NOT EXISTS signups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                participant_id INTEGER NOT NULL REFERENCES participants(id),
                activity TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(participant_id, activity)
            );
            CREATE TABLE IF NOT EXISTS activities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                activity_type TEXT NOT NULL CHECK (activity_type IN ('common','joint')),
                status TEXT NOT NULL DEFAULT 'open'
                    CHECK (status IN ('draft','open','closed','completed','cancelled')),
                created_at TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                participant_id INTEGER NOT NULL REFERENCES participants(id),
                activity TEXT NOT NULL,
                minutes INTEGER NOT NULL CHECK (minutes > 0),
                log_date TEXT NOT NULL
            );
            """
        )
        conn.executemany(
            "INSERT OR IGNORE INTO activities (name, activity_type) VALUES (?, 'common')",
            [(name,) for name in COMMON_ACTIVITIES],
        )


def add_activity(name, activity_type, db_path=None):
    """Add a common or joint activity. False if name already exists."""
    name = (name or "").strip()
    if not name or activity_type not in ("common", "joint"):
        return False
    init_db(db_path)
    with _connect(db_path) as conn:
        cur = conn.execute(
            "INSERT OR IGNORE INTO activities (name, activity_type) VALUES (?, ?)",
            (name, activity_type),
        )
        return cur.rowcount == 1


def list_activities(activity_type=None, db_path=None):
    """Return [(name, activity_type)], optionally filtered by type."""
    init_db(db_path)
    with _connect(db_path) as conn:
        if activity_type:
            rows = conn.execute(
                "SELECT name, activity_type FROM activities "
                "WHERE activity_type = ? AND status = 'open' ORDER BY id",
                (activity_type,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT name, activity_type FROM activities "
                "WHERE status = 'open' ORDER BY activity_type, id"
            ).fetchall()
    return [(r["name"], r["activity_type"]) for r in rows]


def save_signup(name, email, activity, db_path=None):
    """Save a signup. Returns True if new, False if duplicate."""
    init_db(db_path)
    activity = (activity or "").strip()
    with _connect(db_path) as conn:
        known = conn.execute(
            "SELECT 1 FROM activities WHERE name = ? AND status = 'open'", (activity,)
        ).fetchone()
    if known is None:
        return False
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect(db_path) as conn:
        conn.execute(
            "INSERT INTO participants (name, email) VALUES (?, ?) "
            "ON CONFLICT(email) DO UPDATE SET name = excluded.name",
            (name.strip(), email.strip().lower()),
        )
        pid = conn.execute(
            "SELECT id FROM participants WHERE email = ?", (email.strip().lower(),)
        ).fetchone()["id"]
        cur = conn.execute(
            "INSERT OR IGNORE INTO signups (participant_id, activity, created_at) VALUES (?, ?, ?)",
            (pid, activity, now),
        )
        return cur.rowcount == 1


def log_activity(email, activity, minutes, db_path=None):
    init_db(db_path)
    today = datetime.now(timezone.utc).date().isoformat()
    with _connect(db_path) as conn:
        row = conn.execute(
            """
            SELECT p.id FROM participants p
            JOIN signups s ON s.participant_id = p.id
            WHERE p.email = ? AND s.activity = ?
            """,
            (email.strip().lower(), activity),
        ).fetchone()
        if row is None:
            return False
        conn.execute(
            "INSERT INTO activity_logs (participant_id, activity, minutes, log_date) VALUES (?, ?, ?, ?)",
            (row["id"], activity, int(minutes), today),
        )
        return True


def get_signups_by_activity(db_path=None):
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT activity, COUNT(*) AS n FROM signups GROUP BY activity ORDER BY n DESC"
        ).fetchall()
    return [(r["activity"], r["n"]) for r in rows]


def get_leaderboard(db_path=None, limit=10):
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT p.name AS name, SUM(l.minutes) AS total
            FROM activity_logs l JOIN participants p ON p.id = l.participant_id
            GROUP BY p.id ORDER BY total DESC LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [(r["name"], r["total"]) for r in rows]


def get_participant_ids(db_path=None):
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute("SELECT id FROM participants ORDER BY id").fetchall()
    return [r["id"] for r in rows]


def get_participant_id(email, db_path=None):
    """Return the participant id for ``email``, or None if unknown."""
    email = (email or "").strip().lower()
    if not email:
        return None
    init_db(db_path)
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT id FROM participants WHERE email = ?", (email,)
        ).fetchone()
    return None if row is None else row["id"]


def get_activity_log_rows(db_path=None, participant_id=None):
    """Raw log rows for analytics: (participant_id, log_date, minutes).

    When ``participant_id`` is set, only that participant's rows are returned.
    """
    init_db(db_path)
    with _connect(db_path) as conn:
        if participant_id is None:
            rows = conn.execute(
                "SELECT participant_id, log_date, minutes FROM activity_logs "
                "ORDER BY log_date, id"
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT participant_id, log_date, minutes FROM activity_logs "
                "WHERE participant_id = ? ORDER BY log_date, id",
                (participant_id,),
            ).fetchall()
    return [(r["participant_id"], r["log_date"], r["minutes"]) for r in rows]


def get_totals(db_path=None):
    init_db(db_path)
    with _connect(db_path) as conn:
        signups = conn.execute("SELECT COUNT(*) AS n FROM signups").fetchone()["n"]
        people = conn.execute("SELECT COUNT(*) AS n FROM participants").fetchone()["n"]
        minutes = conn.execute(
            "SELECT COALESCE(SUM(minutes), 0) AS n FROM activity_logs"
        ).fetchone()["n"]
    return {"signups": signups, "participants": people, "minutes": minutes}
