from datetime import date, timedelta
from src.repositories.database_repository import get_db

MAX_RANGE_DAYS = 366


def parse_range(start_str, end_str):
    """Validate an ISO date range for charts. Returns (start, end) as date objects."""
    try:
        start = date.fromisoformat(start_str)
        end = date.fromisoformat(end_str)
    except (TypeError, ValueError):
        raise ValueError("Enter valid start and end dates.")
    if end < start:
        raise ValueError("The end date cannot be before the start date.")
    if (end - start).days > MAX_RANGE_DAYS:
        raise ValueError("Choose a date range of one year or less.")
    return start, end


def weight_series(path, uid, start, end):
    """Weight over time (kg), oldest first. Uses one indexed range query."""
    with get_db(path) as db:
        rows = db.execute("""SELECT record_date, weight_kg FROM weight_records
                             WHERE user_id=? AND record_date BETWEEN ? AND ?
                             ORDER BY record_date, record_id""", (uid, start.isoformat(), end.isoformat())).fetchall()
    return [{"label": r["record_date"], "value": r["weight_kg"]} for r in rows]


def workout_frequency(path, uid, start, end):
    """Workouts per week (weeks start on Monday), oldest first. Weeks with no workouts are included as 0."""
    with get_db(path) as db:
        rows = db.execute("""SELECT workout_date FROM workouts
                             WHERE user_id=? AND workout_date BETWEEN ? AND ?""",
                          (uid, start.isoformat(), end.isoformat())).fetchall()
    counts = {}
    for r in rows:
        d = date.fromisoformat(r["workout_date"])
        week_start = d - timedelta(days=d.weekday())
        counts[week_start] = counts.get(week_start, 0) + 1
    series = []
    week = start - timedelta(days=start.weekday())
    while week <= end:
        series.append({"label": week.isoformat(), "value": counts.get(week, 0)})
        week += timedelta(days=7)
    return series


def calories_vs_target(path, uid, start, end):
    """Daily calorie total against the daily calorie goal active on each day (FR-18, FR-16)."""
    with get_db(path) as db:
        totals = {r["meal_date"]: r["total"] for r in db.execute(
            """SELECT m.meal_date, SUM(mi.calculated_calories) AS total FROM meals m
               JOIN meal_items mi ON mi.meal_id = m.meal_id
               WHERE m.user_id=? AND m.meal_date BETWEEN ? AND ? GROUP BY m.meal_date""",
            (uid, start.isoformat(), end.isoformat()))}
        goals = [dict(g) for g in db.execute(
            """SELECT target_value, start_date, end_date FROM fitness_goals
               WHERE user_id=? AND goal_type='daily_calories' AND start_date<=?
               AND (end_date IS NULL OR end_date>=?) ORDER BY start_date, goal_id""",
            (uid, end.isoformat(), start.isoformat()))]
    series = []
    day = start
    while day <= end:
        iso = day.isoformat()
        target = None
        for g in goals:  # later goals override earlier ones
            if g["start_date"] <= iso and (g["end_date"] is None or g["end_date"] >= iso):
                target = g["target_value"]
        series.append({"label": iso, "value": round(totals.get(iso, 0.0), 2), "target": target})
        day += timedelta(days=1)
    return series
