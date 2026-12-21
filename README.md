# Sport Participation Assistant 運動參與提升助手

A Cantonese-language Streamlit application designed to encourage sports
participation among students in Hong Kong.

**Live demo:** https://luisqaqa-sport-app-app-8k8g8m.streamlit.app/

## Related project

MoveMate works with the [University Virtual Booking System](https://github.com/luisqaqa/university-booking-system)
([live demo](https://university-booking-system.streamlit.app/)): the booking
system creates an Ed25519-signed receipt with barcode/QR, the booker checks
in, and MoveMate awards MM Points for the verified activity. The same
receipt flow is also simulated inside this app.


## Architecture

```mermaid
flowchart TD
    A[Streamlit UI] --> B[Validation]
    A --> C[Analytics]
    B --> D{Backend selector}
    C --> D
    D -->|hosted| E[(Supabase PostgreSQL)]
    D -->|local| F[(SQLite)]
    E --> G[Charts and Leaderboard]
    F --> G
```

The hosted demo stores records in Supabase (PostgreSQL), so sign-ups and
exercise logs survive app restarts. When no Supabase credentials are
configured, the same code falls back to a local SQLite database, which is
how the test suite runs.

## Features

Live in the hosted demo:

- Browse recommended sports activities
- Register for an activity, with input validation and duplicate prevention
  (unique email; one sign-up per participant and activity)
- Log exercise minutes against your registration — sign-up is required
  before logging
- Participation analytics computed from stored records (pandas):
  weekly logged minutes (Monday-start weeks, empty weeks shown as 0),
  return rate, sign-up-to-active rate, and engagement segments by number
  of distinct log days
- Sports facility map (illustrative Hong Kong locations)
- Rule-based, personalised fitness recommendations
- Leaderboard calculated from recorded activity

Implemented in the backend and covered by tests, not yet exposed in the UI:

- Activities table separating common activities from joint activities
  (`activity_type` of `common` / `joint`, activity name unique so the
  same activity cannot be recorded under two spellings)
- Venue spot reservations: venue, date, time and capacity, with no
  double booking and a full slot closed to further reservations
- MM Points from a verified venue booking receipt (for example a university
  venue booking receipt): participant 1 point, enabler or leader 2 points
  per session, because sport is frequent. A receipt reference is unique,
  so the same receipt cannot be claimed twice, and unverified receipts
  earn nothing. This is an in-app score for frequent sport, separate from
  any official university points.

Buttons present in the UI but not yet configured:

- Google and Microsoft school-account login (the school tenant does not
  let student accounts register applications, so this needs a personal
  multi-tenant registration or school IT approval)
- Strava, Polar and Google Health activity sync (OAuth client setup
  pending)

Until login is configured, recording is manual: register, then log your
own minutes.

## Tech stack

- Python, Streamlit, pandas
- Supabase (PostgreSQL) via REST for the hosted demo; SQLite locally
- pytest for unit tests (35 tests), GitHub Actions for CI

## Installation

```bash
pip install -r requirements.txt
streamlit run app.py
```

To use Supabase instead of local SQLite, set `SUPABASE_URL` and
`SUPABASE_KEY` in the environment or in Streamlit secrets, and create the
tables with `supabase_schema.sql`.

## Project structure

```text
sport-app/
├── app.py                    # Streamlit UI
├── conftest.py               # test import path setup
├── supabase_schema.sql       # PostgreSQL schema for the hosted demo
├── data/
│   ├── backend.py            # selects Supabase or SQLite
│   ├── supabase_backend.py   # Supabase REST backend
│   ├── database.py           # SQLite persistence
│   └── activities.py         # common / joint activity classification
├── utils/
│   ├── validation.py         # sign-up input validation
│   ├── analytics.py          # weekly trend, return rate, segments
│   ├── mm_points.py          # MM Points and booking-receipt rules
│   ├── venue_spots.py        # venue spot capacity rules
│   ├── google_health.py      # Google Health OAuth helpers
│   └── recommendations.py    # rule-based fitness advice
├── tests/                    # pytest unit tests
└── .github/workflows/        # CI: run tests on push / pull request
```

## Database design

| Table | Fields |
|---|---|
| participants | id, name, email (unique) |
| signups | id, participant_id, activity, created_at, unique per participant + activity |
| activity_logs | id, participant_id, activity, minutes, log_date |
| activities | id, name (unique), activity_type (`common` / `joint`), category, status, created_at |
| venue_spots | id, activity_id, venue, spot_date, spot_time, capacity, unique per venue + date + time |
| spot_reservations | id, spot_id, participant_id, created_at, unique per spot + participant |
| booking_receipts | id, receipt_ref (unique), participant_id, activity_id, venue, booking_date, role, mm_points, verified, created_at |

Charts and the leaderboard are generated from these records; when no
records exist the app shows an empty state instead of sample statistics.
Any dataset used for design work is synthetic and labelled as such.

## Testing

```bash
pip install pytest
pytest
```

## Known limitations

- Login and activity-sync integrations are not configured yet (see
  above); identity is not verified, so records are self-reported.
- Before collecting real student data at scale, verified identity and
  row-level security policies are required; the current deployment is a
  portfolio demo, not an official university system, and its MM Points
  are in-app demo points, not official university points.
- Facility locations are illustrative examples, not a verified directory.
- Fitness recommendations are transparent rules, not a medical assessment.

## Analytics definitions

- **Weekly minutes**: exercise minutes grouped by week starting Monday; weeks with no logs show 0.
- **Returning rate**: participants who logged activity on at least two distinct days, divided by all participants.
- **Logged-after-signup rate**: signups with at least one activity log, divided by all signups.
- **Activity segments**: participants grouped by distinct active days (0 / 1 / 2-3 / 4+).

All figures are computed from stored records.

