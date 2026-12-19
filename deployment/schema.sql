-- Generated from src/database/schema.py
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
CREATE TABLE IF NOT EXISTS routines (
 routine_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 name TEXT NOT NULL CHECK(length(name)<=100), description TEXT CHECK(description IS NULL OR length(description)<=300),
 share_token TEXT UNIQUE, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS routine_exercises (
 routine_exercise_id INTEGER PRIMARY KEY AUTOINCREMENT,
 routine_id INTEGER NOT NULL REFERENCES routines(routine_id) ON DELETE CASCADE,
 exercise_name TEXT NOT NULL, sets INTEGER CHECK(sets IS NULL OR sets>=0),
 repetitions INTEGER CHECK(repetitions IS NULL OR repetitions>=0),
 distance_km REAL CHECK(distance_km IS NULL OR distance_km>=0),
 load_kg REAL CHECK(load_kg IS NULL OR load_kg>=0)
);
CREATE INDEX IF NOT EXISTS idx_workouts_user_date ON workouts(user_id, workout_date);
CREATE INDEX IF NOT EXISTS idx_weights_user_date ON weight_records(user_id, record_date);
CREATE INDEX IF NOT EXISTS idx_water_user_date ON water_intake_records(user_id, record_date);
CREATE INDEX IF NOT EXISTS idx_sleep_user_date ON sleep_records(user_id, sleep_date);
CREATE INDEX IF NOT EXISTS idx_routines_user ON routines(user_id);
