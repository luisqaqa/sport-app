"""Keep streak and calendar views scoped to one participant."""


def log_dates_for_participant(log_rows, participant_id):
    """Return log dates that belong to ``participant_id`` only.

    ``log_rows`` is an iterable of ``(participant_id, log_date, ...)``.
    A missing participant id yields no dates, so the UI cannot fall back
    to aggregating every user's activity.
    """
    if participant_id is None:
        return []
    dates = []
    for row in log_rows or ():
        if not row or len(row) < 2:
            continue
        if row[0] == participant_id:
            dates.append(row[1])
    return dates
