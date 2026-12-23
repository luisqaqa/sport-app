# MoveMate 郁一郁 — Sport Participation Assistant

**MoveMate** is the product name of this Cantonese-language Streamlit
application. The GitHub repository is hosted as
[`sport-app`](https://github.com/luisqaqa/sport-app); both names refer to
the same project. The app is designed to encourage sports participation
among students in Hong Kong.

**Live demo:** https://luisqaqa-sport-app-app-8k8g8m.streamlit.app/

## Related project

MoveMate works with the [University Virtual Booking System](https://github.com/luisqaqa/university-booking-system)
([live demo](https://university-booking-system.streamlit.app/)): the booking
system creates an Ed25519-signed receipt with barcode/QR, the booker checks
in, and MoveMate awards MM Points only after the receipt signature is
verified. The same receipt flow is also simulated inside this app.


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
- Leaderboard calculated from recorded activity, with HTML-escaped names
- Per-user exercise streak and monthly calendar (scoped to the active
  participant, not aggregated across every user)
- MM Points from a verified venue booking receipt: participant 1 point,
  enabler or leader 2 points per session. A receipt must carry a valid
  Ed25519 signature; unverified, tampered, or duplicate receipts earn
  nothing. This is an in-app score for frequent sport, separate from any
  official university points.

Implemented in the backend and covered by tests, not yet exposed in the UI:

- Activities table separating common activities from joint activities
  (`activity_type` of `common` / `joint`, activity name unique so the
  same activity cannot be recorded under two spellings)
- Venue spot reservations: venue, date, time and capacity, with no
  double booking and a full slot closed to further reservations

Buttons present in the UI but not yet configured:

- Google and Microsoft school-account login (the school tenant does not
  let student accounts register applications, so this needs a personal
  multi-tenant registration or school IT approval)
- Strava, Polar and Google Health activity sync (OAuth client setup
  pending)

Until login is configured, recording is manual: register, then log your
own minutes. After a successful sign-up or log, that email is treated as
the active participant for the streak and calendar.

## Tech stack

- Python, Streamlit, pandas
- Supabase (PostgreSQL) via REST for the hosted demo; SQLite locally
- pytest for unit tests (62 tests), GitHub Actions for CI

## Installation

```bash
pip install -r requirements.txt
streamlit run app.py
```

To use Supabase instead of local SQLite, set `SUPABASE_URL` and
`SUPABASE_KEY` in the environment or in Streamlit secrets, and create the
tables with `supabase_schema.sql`. That schema enables Row-Level Security
and least-privilege policies for the publishable/anon key.

## Project structure

```text
sport-app/                      # repository name; product name is MoveMate
├── app.py                      # Streamlit UI
├── conftest.py                 # test import path setup
├── supabase_schema.sql         # PostgreSQL schema, RLS, and policies
├── data/
│   ├── backend.py              # selects Supabase or SQLite
│   ├── supabase_backend.py     # Supabase REST backend
│   ├── database.py             # SQLite persistence
│   └── activities.py           # common / joint activity classification
├── utils/
│   ├── analytics.py            # weekly trend, return rate, segments
│   ├── email_verify.py         # school-email checks and login-link helpers
│   ├── exercise_calendar.py    # monthly activity calendar grid
│   ├── google_health.py        # Google Health OAuth helpers
│   ├── html_safety.py          # HTML escaping for leaderboard and labels
│   ├── matching.py             # sport-buddy match scoring
│   ├── mm_points.py            # MM Points and booking-receipt rules
│   ├── receipts.py             # signature verification before awarding points
│   ├── recommendations.py      # rule-based fitness advice
│   ├── streaks.py              # consecutive-day exercise streaks
│   ├── user_scope.py           # keep streak/calendar rows on one participant
│   ├── validation.py           # sign-up input validation
│   ├── venue_spots.py          # venue spot capacity rules
│   └── virtual_booking.py      # in-app signed booking-receipt simulation
├── tests/                      # pytest unit tests
└── .github/workflows/          # CI: run tests on push / pull request
```

This repository does not include screenshot image files. UI screenshots
are omitted rather than linked to missing paths.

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

Row-Level Security is enabled on every table. The publishable/anon key
can read the public catalog and demo records and can insert sign-ups,
logs, and unverified receipts; it cannot update or delete catalog rows
or mark a receipt as verified.

Charts and the leaderboard are generated from these records; when no
records exist the app shows an empty state instead of sample statistics.
Any dataset used for design work is synthetic and labelled as such.

## Testing

```bash
pip install pytest
pytest
```

The suite currently contains 62 tests.

## Known limitations

- Login and activity-sync integrations are not configured yet (see
  above); identity is not verified, so records are self-reported.
- The current deployment is a portfolio demo, not an official university
  system, and its MM Points are in-app demo points, not official
  university points. RLS is enabled for the hosted schema, but a
  production launch would still need verified identity so each user can
  read only their own rows.
- Facility locations are illustrative examples, not a verified directory.
- Fitness recommendations are transparent rules, not a medical assessment.

## Analytics definitions

- **Weekly minutes**: exercise minutes grouped by week starting Monday; weeks with no logs show 0.
- **Returning rate**: participants who logged activity on at least two distinct days, divided by all participants.
- **Logged-after-signup rate**: signups with at least one activity log, divided by all signups.
- **Activity segments**: participants grouped by distinct active days (0 / 1 / 2-3 / 4+).

All figures are computed from stored records.

## MM Points

- Participant: 1 point per verified session
- Enabler or leader: 2 points per verified session
- Unverified, tampered, or already claimed receipts: 0 points

The UI copy, `utils/mm_points.py`, and this README use the same rule.
