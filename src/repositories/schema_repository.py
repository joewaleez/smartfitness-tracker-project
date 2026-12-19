from pathlib import Path
from src.repositories.database_repository import get_db

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS users (
 user_id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL CHECK(length(name)<=100),
 email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, date_of_birth TEXT,
 height_cm REAL CHECK(height_cm IS NULL OR height_cm>0),
 preferred_units TEXT NOT NULL DEFAULT 'metric' CHECK(preferred_units IN ('metric','imperial')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS password_reset_tokens (
 token_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 token_hash TEXT NOT NULL, expires_at TEXT NOT NULL, used INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS fitness_goals (
 goal_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 goal_type TEXT NOT NULL CHECK(goal_type IN ('daily_calories','weekly_workouts','target_weight','daily_water')),
 target_value REAL NOT NULL CHECK(target_value>0), start_date TEXT NOT NULL, end_date TEXT
);
CREATE TABLE IF NOT EXISTS workouts (
 workout_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 workout_date TEXT NOT NULL, workout_type TEXT NOT NULL, duration_min INTEGER NOT NULL CHECK(duration_min>0),
 notes TEXT CHECK(notes IS NULL OR length(notes)<=500)
);
CREATE TABLE IF NOT EXISTS exercise_entries (
 entry_id INTEGER PRIMARY KEY AUTOINCREMENT, workout_id INTEGER NOT NULL REFERENCES workouts(workout_id) ON DELETE CASCADE,
 exercise_name TEXT NOT NULL, sets INTEGER CHECK(sets IS NULL OR sets>=0),
 repetitions INTEGER CHECK(repetitions IS NULL OR repetitions>=0),
 distance_km REAL CHECK(distance_km IS NULL OR distance_km>=0),
 load_kg REAL CHECK(load_kg IS NULL OR load_kg>=0)
);
CREATE TABLE IF NOT EXISTS meals (
 meal_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 meal_date TEXT NOT NULL, meal_type TEXT NOT NULL CHECK(meal_type IN ('breakfast','lunch','dinner','snack'))
);
CREATE TABLE IF NOT EXISTS food_items (
 food_id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
 calories_per_serving REAL NOT NULL CHECK(calories_per_serving>=0), serving_description TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS meal_items (
 meal_item_id INTEGER PRIMARY KEY AUTOINCREMENT, meal_id INTEGER NOT NULL REFERENCES meals(meal_id) ON DELETE CASCADE,
 food_id INTEGER NOT NULL REFERENCES food_items(food_id), quantity REAL NOT NULL CHECK(quantity>0),
 calculated_calories REAL NOT NULL CHECK(calculated_calories>=0)
);
CREATE TABLE IF NOT EXISTS weight_records (
 record_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 record_date TEXT NOT NULL, weight_kg REAL NOT NULL CHECK(weight_kg>0)
);
CREATE TABLE IF NOT EXISTS water_intake_records (
 record_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 record_date TEXT NOT NULL, amount_ml INTEGER NOT NULL CHECK(amount_ml>0)
);
CREATE TABLE IF NOT EXISTS sleep_records (
 record_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 sleep_date TEXT NOT NULL, bedtime TEXT NOT NULL, wake_up_time TEXT NOT NULL, duration_min INTEGER NOT NULL CHECK(duration_min>0)
);
CREATE TABLE IF NOT EXISTS workout_routines (
 routine_id INTEGER PRIMARY KEY AUTOINCREMENT,
 user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 routine_name TEXT NOT NULL CHECK(length(routine_name) BETWEEN 1 AND 100),
 description TEXT CHECK(description IS NULL OR length(description)<=500),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS routine_exercises (
 routine_exercise_id INTEGER PRIMARY KEY AUTOINCREMENT,
 routine_id INTEGER NOT NULL REFERENCES workout_routines(routine_id) ON DELETE CASCADE,
 exercise_name TEXT NOT NULL,
 sets INTEGER CHECK(sets IS NULL OR sets>=0),
 repetitions INTEGER CHECK(repetitions IS NULL OR repetitions>=0),
 distance_km REAL CHECK(distance_km IS NULL OR distance_km>=0),
 load_kg REAL CHECK(load_kg IS NULL OR load_kg>=0)
);
CREATE INDEX IF NOT EXISTS idx_routines_user ON workout_routines(user_id);
CREATE INDEX IF NOT EXISTS idx_workouts_user_date ON workouts(user_id, workout_date);
CREATE INDEX IF NOT EXISTS idx_weights_user_date ON weight_records(user_id, record_date);
CREATE INDEX IF NOT EXISTS idx_water_user_date ON water_intake_records(user_id, record_date);
CREATE INDEX IF NOT EXISTS idx_sleep_user_date ON sleep_records(user_id, sleep_date);
"""

# Reference calorie values (approximate, per serving). Used as the food catalogue for FR-12 to FR-14.
SEED_FOODS = [
    ("Boiled egg", 78, "1 large egg"),
    ("Cooked white rice", 205, "1 cup (158 g)"),
    ("Cooked pasta", 220, "1 cup (140 g)"),
    ("Whole wheat bread", 80, "1 slice (28 g)"),
    ("Oatmeal, cooked", 166, "1 cup (234 g)"),
    ("Grilled chicken breast", 165, "100 g"),
    ("Cooked salmon", 206, "100 g"),
    ("Lentil soup", 230, "1 cup (240 g)"),
    ("Falafel", 333, "100 g"),
    ("Plain Greek yogurt", 100, "170 g container"),
    ("Whole milk", 149, "1 cup (244 ml)"),
    ("Banana", 105, "1 medium"),
    ("Apple", 95, "1 medium"),
    ("Broccoli, cooked", 55, "1 cup (156 g)"),
    ("Olive oil", 119, "1 tbsp (13.5 g)"),
    ("Almonds", 164, "28 g (about 23 nuts)"),
]

def seed_food_items(db):
    """Insert the reference food catalogue once (only when the table is empty)."""
    if db.execute("SELECT COUNT(*) FROM food_items").fetchone()[0] == 0:
        db.executemany("INSERT INTO food_items(name,calories_per_serving,serving_description) VALUES(?,?,?)", SEED_FOODS)

def init_db(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with get_db(path) as db:
        db.executescript(SCHEMA)
        seed_food_items(db)
