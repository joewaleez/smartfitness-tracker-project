"""Read-only aggregate queries used by the weekly activity summary."""
from src.repositories.database_repository import get_db

class InsightsRepository:
    def weekly_summary(self, path, user_id, start_date, end_date):
        with get_db(path) as db:
            workout = db.execute("""SELECT COUNT(*) AS sessions, COALESCE(SUM(duration_min),0) AS minutes
                FROM workouts WHERE user_id=? AND workout_date BETWEEN ? AND ?""",
                (user_id, start_date, end_date)).fetchone()
            meals = db.execute("""SELECT COALESCE(SUM(mi.calculated_calories),0) AS calories
                FROM meals m JOIN meal_items mi ON mi.meal_id=m.meal_id
                WHERE m.user_id=? AND m.meal_date BETWEEN ? AND ?""",
                (user_id, start_date, end_date)).fetchone()
            water = db.execute("""SELECT COALESCE(SUM(amount_ml),0) AS water_ml
                FROM water_intake_records WHERE user_id=? AND record_date BETWEEN ? AND ?""",
                (user_id, start_date, end_date)).fetchone()
            sleep = db.execute("""SELECT COALESCE(SUM(duration_min),0) AS sleep_min
                FROM sleep_records WHERE user_id=? AND sleep_date BETWEEN ? AND ?""",
                (user_id, start_date, end_date)).fetchone()
            return {**dict(workout), **dict(meals), **dict(water), **dict(sleep)}
