from src.repositories import GoalRepository

ALLOWED_GOALS = {"daily_calories", "weekly_workouts", "target_weight", "daily_water"}


def add_goal(path, uid, kind, value, start, end=None):
    if kind not in ALLOWED_GOALS or float(value) <= 0:
        raise ValueError("Choose a valid goal and a positive target.")
    if not start:
        raise ValueError("Start date is required.")
    if end and end < start:
        raise ValueError("End date cannot be before the start date.")
    GoalRepository(path).add(uid, kind, float(value), start, end or None)


def goals(path, uid):
    return GoalRepository(path).list_for_user(uid)


def active_goal(path, uid, kind, day):
    """Most recent goal of the given type whose period covers the given ISO date (or None)."""
    return GoalRepository(path).active(uid, kind, day)


def update_goal(path, uid, goal_id, value, end=None):
    """Change the target value and optional end date of one of the user's goals (FR-06 'update')."""
    if float(value) <= 0:
        raise ValueError("Target must be a positive number.")
    repo = GoalRepository(path)
    start = repo.start_date(uid, goal_id)
    if start is None:
        raise ValueError("Goal not found.")
    if end and end < start:
        raise ValueError("End date cannot be before the start date.")
    repo.update(uid, goal_id, float(value), end or None)
