"""Supabase (PostgreSQL) backend via REST. Used when SUPABASE_URL and
SUPABASE_KEY are set in Streamlit secrets / environment; otherwise the
app falls back to local SQLite. Publishable/anon key only."""
import os
import requests

def _cfg():
    url = os.environ.get("SUPABASE_URL", "")
    key = os.environ.get("SUPABASE_KEY", "")
    return url.rstrip("/"), key

def enabled():
    url, key = _cfg()
    return bool(url and key)

def _headers(extra=None):
    _, key = _cfg()
    h = {"apikey": key, "Authorization": f"Bearer {key}",
         "Content-Type": "application/json"}
    if extra:
        h.update(extra)
    return h

def _get(table, params):
    url, _ = _cfg()
    r = requests.get(f"{url}/rest/v1/{table}", headers=_headers(),
                     params=params, timeout=15)
    r.raise_for_status()
    return r.json()

def _post(table, payload, prefer="return=representation"):
    url, _ = _cfg()
    r = requests.post(f"{url}/rest/v1/{table}",
                      headers=_headers({"Prefer": prefer}),
                      json=payload, timeout=15)
    return r

def save_signup(name, email, activity):
    email = email.strip().lower()
    r = _post("participants", {"name": name.strip(), "email": email},
              prefer="resolution=merge-duplicates,return=representation")
    if r.status_code >= 400:
        rows = _get("participants", {"email": f"eq.{email}", "select": "id"})
        pid = rows[0]["id"]
    else:
        pid = r.json()[0]["id"]
    r = _post("signups", {"participant_id": pid, "activity": activity})
    return r.status_code in (200, 201)

def log_activity(email, activity, minutes):
    email = email.strip().lower()
    rows = _get("participants", {"email": f"eq.{email}", "select": "id"})
    if not rows:
        return False
    pid = rows[0]["id"]
    s = _get("signups", {"participant_id": f"eq.{pid}",
                         "activity": f"eq.{activity}", "select": "id"})
    if not s:
        return False
    r = _post("activity_logs", {"participant_id": pid, "activity": activity,
                                "minutes": int(minutes)})
    return r.status_code in (200, 201)

def get_totals():
    return {"participants": len(_get("participants", {"select": "id"})),
            "signups": len(_get("signups", {"select": "id"})),
            "minutes": sum(r["minutes"] for r in _get("activity_logs", {"select": "minutes"}))}

def get_leaderboard(limit=10):
    parts = {r["id"]: r["name"] for r in _get("participants", {"select": "id,name"})}
    totals = {}
    for r in _get("activity_logs", {"select": "participant_id,minutes"}):
        totals[r["participant_id"]] = totals.get(r["participant_id"], 0) + r["minutes"]
    ranked = sorted(totals.items(), key=lambda kv: -kv[1])[:limit]
    return [(parts.get(pid, "?"), total) for pid, total in ranked]

def get_signups_by_activity():
    counts = {}
    for r in _get("signups", {"select": "activity"}):
        counts[r["activity"]] = counts.get(r["activity"], 0) + 1
    return sorted(counts.items(), key=lambda kv: -kv[1])

def get_participant_ids():
    return [r["id"] for r in _get("participants", {"select": "id", "order": "id"})]

def get_participant_id(email):
    """Return the participant id for ``email``, or None if unknown."""
    email = (email or "").strip().lower()
    if not email:
        return None
    rows = _get("participants", {"email": f"eq.{email}", "select": "id"})
    return rows[0]["id"] if rows else None

def get_activity_log_rows(participant_id=None):
    params = {"select": "participant_id,log_date,minutes", "order": "log_date,id"}
    if participant_id is not None:
        params["participant_id"] = f"eq.{participant_id}"
    rows = _get("activity_logs", params)
    return [(r["participant_id"], r["log_date"], r["minutes"]) for r in rows]


def list_activities(activity_type=None):
    params = {"select": "name,activity_type", "status": "eq.open", "order": "id"}
    if activity_type:
        params["activity_type"] = f"eq.{activity_type}"
    return [(r["name"], r["activity_type"]) for r in _get("activities", params)]

def add_activity(name, activity_type):
    name = (name or "").strip()
    if not name or activity_type not in ("common", "joint"):
        return False
    r = _post("activities", {"name": name, "activity_type": activity_type},
              prefer="resolution=ignore-duplicates,return=representation")
    return r.status_code in (200, 201) and bool(r.json())
