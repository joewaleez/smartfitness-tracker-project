"""Repository queries for reusable workout routines and exercise records."""
from src.repositories.database_repository import get_db

class WorkoutRepository:
    def list_routines(self, path, user_id):
        with get_db(path) as db:
            rows = db.execute("SELECT * FROM workout_routines WHERE user_id=? ORDER BY routine_name", (user_id,))
            return [dict(row) for row in rows]

    def get_routine(self, path, user_id, routine_id):
        with get_db(path) as db:
            row = db.execute("SELECT * FROM workout_routines WHERE routine_id=? AND user_id=?",
                             (routine_id, user_id)).fetchone()
            if not row:
                return None
            routine = dict(row)
            routine["exercises"] = [dict(x) for x in db.execute(
                "SELECT * FROM routine_exercises WHERE routine_id=? ORDER BY routine_exercise_id",
                (routine_id,))]
            return routine

    def personal_records(self, path, user_id):
        with get_db(path) as db:
            rows = db.execute("""
                SELECT e.exercise_name, MAX(e.load_kg) AS max_load_kg,
                       MAX(e.distance_km) AS max_distance_km,
                       MAX(e.repetitions) AS max_repetitions
                FROM exercise_entries e JOIN workouts w ON w.workout_id=e.workout_id
                WHERE w.user_id=?
                GROUP BY lower(e.exercise_name)
                ORDER BY lower(e.exercise_name)
            """, (user_id,))
            return [dict(row) for row in rows]
