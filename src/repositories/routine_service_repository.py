"""Business operations for reusable workout routines."""
from src.repositories.database_repository import get_db
from src.repositories.workout_repository import WorkoutRepository
from src.repositories.insights_repository import InsightsRepository

_repo = WorkoutRepository()
_insights = InsightsRepository()

def list_routines(path, user_id):
    return _repo.list_routines(path, user_id)

def get_routine(path, user_id, routine_id):
    return _repo.get_routine(path, user_id, routine_id)

def create_routine(path, user_id, name, description, exercises):
    name = (name or "").strip()
    if not name or len(name) > 100:
        raise ValueError("Routine name is required and must be at most 100 characters.")
    if len((description or "")) > 500:
        raise ValueError("Description must be at most 500 characters.")
    cleaned = []
    for exercise in exercises:
        ex_name = (exercise.get("exercise_name") or "").strip()
        if not ex_name:
            continue
        values = {}
        for key in ("sets", "repetitions", "distance_km", "load_kg"):
            raw = exercise.get(key)
            if raw in (None, ""):
                values[key] = None
                continue
            try:
                number = float(raw)
            except (TypeError, ValueError):
                raise ValueError(f"{key.replace('_', ' ').title()} must be numeric.")
            if number < 0 or (key in ("sets", "repetitions") and not number.is_integer()):
                raise ValueError("Exercise values must be non-negative; sets and repetitions must be whole numbers.")
            values[key] = int(number) if key in ("sets", "repetitions") else number
        cleaned.append((ex_name, values))
    if not cleaned:
        raise ValueError("Add at least one exercise to the routine.")
    if len(cleaned) > 20:
        raise ValueError("A routine can contain at most 20 exercises.")
    with get_db(path) as db:
        cur = db.execute("INSERT INTO workout_routines(user_id,routine_name,description) VALUES(?,?,?)",
                         (user_id, name, (description or "").strip() or None))
        routine_id = cur.lastrowid
        for ex_name, v in cleaned:
            db.execute("""INSERT INTO routine_exercises
                (routine_id,exercise_name,sets,repetitions,distance_km,load_kg)
                VALUES(?,?,?,?,?,?)""",
                (routine_id, ex_name, v["sets"], v["repetitions"], v["distance_km"], v["load_kg"]))
        return routine_id

def delete_routine(path, user_id, routine_id):
    with get_db(path) as db:
        cur = db.execute("DELETE FROM workout_routines WHERE routine_id=? AND user_id=?",
                         (routine_id, user_id))
        return cur.rowcount > 0

def start_workout(path, user_id, routine_id, day, duration, notes=""):
    routine = get_routine(path, user_id, routine_id)
    if not routine:
        raise ValueError("Routine not found.")
    if not day:
        raise ValueError("Workout date is required.")
    try:
        duration = int(duration)
    except (TypeError, ValueError):
        raise ValueError("Duration must be a positive whole number.")
    if duration <= 0:
        raise ValueError("Duration must be a positive whole number.")
    with get_db(path) as db:
        cur = db.execute("""INSERT INTO workouts(user_id,workout_date,workout_type,duration_min,notes)
                            VALUES(?,?,?,?,?)""",
                         (user_id, day, routine["routine_name"], duration, (notes or "").strip()[:500]))
        workout_id = cur.lastrowid
        for ex in routine["exercises"]:
            db.execute("""INSERT INTO exercise_entries
                (workout_id,exercise_name,sets,repetitions,distance_km,load_kg)
                VALUES(?,?,?,?,?,?)""",
                (workout_id, ex["exercise_name"], ex["sets"], ex["repetitions"],
                 ex["distance_km"], ex["load_kg"]))
        return workout_id

def personal_records(path, user_id):
    return _repo.personal_records(path, user_id)

def weekly_summary(path, user_id, start_date, end_date):
    return _insights.weekly_summary(path, user_id, start_date, end_date)
