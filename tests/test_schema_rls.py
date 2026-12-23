from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[1] / "supabase_schema.sql"
TABLES = (
    "participants",
    "signups",
    "activity_logs",
    "activities",
    "venue_spots",
    "spot_reservations",
    "booking_receipts",
)


def test_schema_enables_rls_and_does_not_disable_it():
    sql = SCHEMA.read_text(encoding="utf-8").lower()
    assert "disable row level security" not in sql
    for table in TABLES:
        assert f"alter table {table} enable row level security" in sql


def test_schema_defines_least_privilege_policies():
    sql = SCHEMA.read_text(encoding="utf-8").lower()
    assert "create policy" in sql
    assert "booking_receipts_insert_unverified" in sql
    assert "verified = false" in sql
    assert "revoke all on table participants" in sql
    for table in TABLES:
        assert f"on table {table}" in sql
