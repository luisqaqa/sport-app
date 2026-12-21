-- Supabase (PostgreSQL) schema for sport-app
create table if not exists participants (id bigint generated always as identity primary key, name text not null, email text not null unique);
create table if not exists signups (id bigint generated always as identity primary key, participant_id bigint not null references participants(id), activity text not null, created_at timestamptz not null default now(), unique(participant_id, activity));
create table if not exists activity_logs (id bigint generated always as identity primary key, participant_id bigint not null references participants(id), activity text not null, minutes integer not null check (minutes > 0), log_date date not null default current_date);
create table if not exists activities (id bigint generated always as identity primary key, name text not null unique, activity_type text not null check (activity_type in ('common','joint')), category text, status text not null default 'open', created_at timestamptz not null default now());
alter table activities disable row level security;
create table if not exists venue_spots (id bigint generated always as identity primary key, activity_id bigint references activities(id), venue text not null, spot_date date not null, spot_time time not null, capacity integer not null check (capacity > 0), unique(venue, spot_date, spot_time));
create table if not exists spot_reservations (id bigint generated always as identity primary key, spot_id bigint not null references venue_spots(id), participant_id bigint not null references participants(id), created_at timestamptz not null default now(), unique(spot_id, participant_id));
alter table venue_spots disable row level security;
alter table spot_reservations disable row level security;
create table if not exists booking_receipts (id bigint generated always as identity primary key, receipt_ref text not null unique, participant_id bigint references participants(id), activity_id bigint references activities(id), venue text, booking_date date, role text not null default 'participant', mm_points integer not null default 0, verified boolean not null default false, created_at timestamptz not null default now());
alter table booking_receipts disable row level security;
