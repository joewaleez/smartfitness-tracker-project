from src.repositories.database_repository import get_db

ALLOWED_GOALS = {"daily_calories", "weekly_workouts", "target_weight", "daily_water"}


def add_goal(path, uid, kind, value, start, end=None):
    if kind not in ALLOWED_GOALS or float(value) <= 0:
        raise ValueError("Choose a valid goal and a positive target.")
    if not start:
        raise ValueError("Start date is required.")
    if end and end < start:
        raise ValueError("End date cannot be before the start date.")
    with get_db(path) as db:
        db.execute("INSERT INTO fitness_goals(user_id,goal_type,target_value,start_date,end_date) VALUES(?,?,?,?,?)",
                   (uid, kind, float(value), start, end or None))


def goals(path, uid):
    with get_db(path) as db:
        return [dict(x) for x in db.execute("SELECT * FROM fitness_goals WHERE user_id=? ORDER BY goal_id DESC", (uid,))]


def active_goal(path, uid, kind, day):
    """Most recent goal of the given type whose period covers the given ISO date (or None)."""
    with get_db(path) as db:
        row = db.execute(
            """SELECT * FROM fitness_goals WHERE user_id=? AND goal_type=? AND start_date<=?
               AND (end_date IS NULL OR end_date>=?) ORDER BY start_date DESC, goal_id DESC LIMIT 1""",
            (uid, kind, day, day)).fetchone()
        return dict(row) if row else None


def update_goal(path, uid, goal_id, value, end=None):
    """Change the target value and optional end date of one of the user's goals (FR-06 'update')."""
    if float(value) <= 0:
        raise ValueError("Target must be a positive number.")
    with get_db(path) as db:
        row = db.execute("SELECT start_date FROM fitness_goals WHERE goal_id=? AND user_id=?", (goal_id, uid)).fetchone()
        if not row:
            raise ValueError("Goal not found.")
        if end and end < row["start_date"]:
            raise ValueError("End date cannot be before the start date.")
        db.execute("UPDATE fitness_goals SET target_value=?, end_date=? WHERE goal_id=? AND user_id=?",
                   (float(value), end or None, goal_id, uid))
