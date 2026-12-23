"""Backend selector: Supabase in production (secrets set), SQLite locally."""
import os

try:
    import streamlit as st
    for _k in ("SUPABASE_URL", "SUPABASE_KEY"):
        if _k in st.secrets:
            os.environ.setdefault(_k, st.secrets[_k])
except Exception:
    pass

from data import supabase_backend as _sb

if _sb.enabled():
    save_signup = _sb.save_signup
    log_activity = _sb.log_activity
    get_totals = _sb.get_totals
    get_leaderboard = _sb.get_leaderboard
    get_signups_by_activity = _sb.get_signups_by_activity
    get_participant_ids = _sb.get_participant_ids
    get_participant_id = _sb.get_participant_id
    get_activity_log_rows = _sb.get_activity_log_rows
    list_activities = _sb.list_activities
    add_activity = _sb.add_activity
    def init_db(db_path=None):
        return None
else:
    from data.database import (  # noqa: F401
        get_activity_log_rows, get_leaderboard, get_participant_id,
        get_participant_ids, add_activity, get_signups_by_activity, get_totals,
        init_db, list_activities, log_activity, save_signup,
    )
