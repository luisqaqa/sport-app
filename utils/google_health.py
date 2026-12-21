"""Google Health API integration (OAuth 2.0 + exercise sync).

Users sign in with Google and grant the read-only activity scope; their
exercise sessions are fetched from the Google Health API and converted to
minutes for the leaderboard, so nobody has to type minutes by hand.
"""
from datetime import datetime
from urllib.parse import urlencode

import requests

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
EXERCISE_URL = (
    "https://health.googleapis.com/v4/users/me/dataTypes/exercise/dataPoints"
)
SCOPE = (
    "openid email "
    "https://www.googleapis.com/auth/googlehealth.activity_and_fitness.readonly"
)


def build_auth_url(client_id: str, redirect_uri: str) -> str:
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": SCOPE,
        "access_type": "offline",
        "prompt": "consent",
    }
    return f"{AUTH_URL}?{urlencode(params)}"


def exchange_code(client_id, client_secret, redirect_uri, code, session=None):
    http = session or requests
    resp = http.post(
        TOKEN_URL,
        data={
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
            "code": code,
        },
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()


def fetch_exercises(access_token, session=None):
    http = session or requests
    resp = http.get(
        EXERCISE_URL,
        headers={"Authorization": f"Bearer {access_token}"},
        params={"pageSize": 25},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json().get("dataPoints", [])


def exercise_minutes(points) -> int:
    """Total whole minutes across exercise sessions (interval start/end)."""
    total = 0
    for point in points:
        exercise = point.get("exercise", {})
        interval = exercise.get("interval", {})
        start, end = interval.get("startTime"), interval.get("endTime")
        if not start or not end:
            continue
        try:
            delta = datetime.fromisoformat(end.replace("Z", "+00:00")) - \
                datetime.fromisoformat(start.replace("Z", "+00:00"))
        except ValueError:
            continue
        total += max(int(delta.total_seconds() // 60), 0)
    return total
