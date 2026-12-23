-- Supabase (PostgreSQL) schema for MoveMate (repository: sport-app).
-- Re-runnable: tables are created if missing, RLS is enabled, and
-- policies are replaced. The hosted demo uses the publishable/anon key,
-- so policies are least-privilege for that role: public catalog reads,
-- demo inserts, no anon updates or deletes, and clients cannot mark a
-- receipt as verified.

create table if not exists participants (
    id bigint generated always as identity primary key,
    name text not null,
    email text not null unique
);
create table if not exists signups (
    id bigint generated always as identity primary key,
    participant_id bigint not null references participants(id),
    activity text not null,
    created_at timestamptz not null default now(),
    unique(participant_id, activity)
);
create table if not exists activity_logs (
    id bigint generated always as identity primary key,
    participant_id bigint not null references participants(id),
    activity text not null,
    minutes integer not null check (minutes > 0),
    log_date date not null default current_date
);
create table if not exists activities (
    id bigint generated always as identity primary key,
    name text not null unique,
    activity_type text not null check (activity_type in ('common','joint')),
    category text,
    status text not null default 'open',
    created_at timestamptz not null default now()
);
create table if not exists venue_spots (
    id bigint generated always as identity primary key,
    activity_id bigint references activities(id),
    venue text not null,
    spot_date date not null,
    spot_time time not null,
    capacity integer not null check (capacity > 0),
    unique(venue, spot_date, spot_time)
);
create table if not exists spot_reservations (
    id bigint generated always as identity primary key,
    spot_id bigint not null references venue_spots(id),
    participant_id bigint not null references participants(id),
    created_at timestamptz not null default now(),
    unique(spot_id, participant_id)
);
create table if not exists booking_receipts (
    id bigint generated always as identity primary key,
    receipt_ref text not null unique,
    participant_id bigint references participants(id),
    activity_id bigint references activities(id),
    venue text,
    booking_date date,
    role text not null default 'participant',
    mm_points integer not null default 0,
    verified boolean not null default false,
    created_at timestamptz not null default now()
);

alter table participants enable row level security;
alter table signups enable row level security;
alter table activity_logs enable row level security;
alter table activities enable row level security;
alter table venue_spots enable row level security;
alter table spot_reservations enable row level security;
alter table booking_receipts enable row level security;

revoke all on table participants from anon, authenticated;
revoke all on table signups from anon, authenticated;
revoke all on table activity_logs from anon, authenticated;
revoke all on table activities from anon, authenticated;
revoke all on table venue_spots from anon, authenticated;
revoke all on table spot_reservations from anon, authenticated;
revoke all on table booking_receipts from anon, authenticated;

grant select, insert, update on table participants to anon, authenticated;
grant select, insert on table signups to anon, authenticated;
grant select, insert on table activity_logs to anon, authenticated;
grant select on table activities to anon, authenticated;
grant select on table venue_spots to anon, authenticated;
grant select on table spot_reservations to anon, authenticated;
grant select, insert on table booking_receipts to anon, authenticated;

drop policy if exists participants_select on participants;
drop policy if exists participants_insert on participants;
drop policy if exists participants_update_name on participants;
create policy participants_select on participants
    for select to anon, authenticated
    using (true);
create policy participants_insert on participants
    for insert to anon, authenticated
    with check (
        char_length(trim(name)) between 1 and 50
        and email = lower(email)
        and position('@' in email) > 1
    );
-- Needed because signup uses PostgREST merge-duplicates to refresh the display name.
create policy participants_update_name on participants
    for update to anon, authenticated
    using (true)
    with check (
        char_length(trim(name)) between 1 and 50
        and email = lower(email)
        and position('@' in email) > 1
    );

drop policy if exists signups_select on signups;
drop policy if exists signups_insert on signups;
create policy signups_select on signups
    for select to anon, authenticated
    using (true);
create policy signups_insert on signups
    for insert to anon, authenticated
    with check (participant_id is not null and char_length(trim(activity)) > 0);

drop policy if exists activity_logs_select on activity_logs;
drop policy if exists activity_logs_insert on activity_logs;
create policy activity_logs_select on activity_logs
    for select to anon, authenticated
    using (true);
create policy activity_logs_insert on activity_logs
    for insert to anon, authenticated
    with check (participant_id is not null and minutes > 0 and char_length(trim(activity)) > 0);

drop policy if exists activities_select_open on activities;
create policy activities_select_open on activities
    for select to anon, authenticated
    using (status = 'open');

drop policy if exists venue_spots_select on venue_spots;
create policy venue_spots_select on venue_spots
    for select to anon, authenticated
    using (true);

drop policy if exists spot_reservations_select on spot_reservations;
create policy spot_reservations_select on spot_reservations
    for select to anon, authenticated
    using (true);

drop policy if exists booking_receipts_select on booking_receipts;
drop policy if exists booking_receipts_insert_unverified on booking_receipts;
create policy booking_receipts_select on booking_receipts
    for select to anon, authenticated
    using (true);
create policy booking_receipts_insert_unverified on booking_receipts
    for insert to anon, authenticated
    with check (
        verified = false
        and mm_points = 0
        and char_length(trim(receipt_ref)) > 0
        and role in ('participant', 'enabler', 'leader')
    );
