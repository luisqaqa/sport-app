"""Monthly exercise calendar: which days have activity."""
import calendar as _cal
from datetime import date

def month_grid(year, month, active_dates):
    active = {str(d)[:10] for d in active_dates if d}
    weeks = []
    for week in _cal.monthcalendar(year, month):
        row = []
        for day in week:
            if day == 0:
                row.append((None, False))
            else:
                iso = date(year, month, day).isoformat()
                row.append((day, iso in active))
        weeks.append(row)
    return weeks
