from utils.google_health import build_auth_url, exercise_minutes

def test_auth_url_has_scope():
    url = build_auth_url("cid", "https://example.com/")
    assert "activity_and_fitness.readonly" in url and "client_id=cid" in url

def test_exercise_minutes():
    points = [{"exercise": {"interval": {
        "startTime": "2026-12-20T08:00:00Z",
        "endTime": "2026-12-20T08:45:00Z"}}}]
    assert exercise_minutes(points) == 45
    assert exercise_minutes([]) == 0
