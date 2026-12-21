from utils.exercise_calendar import month_grid

def test_active_day_coloured():
    grid = month_grid(2026, 12, ["2026-12-20"])
    flat = [c for week in grid for c in week]
    assert (20, True) in flat
    assert (21, False) in flat
