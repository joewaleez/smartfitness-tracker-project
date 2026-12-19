"""Repository queries for exporting only the authenticated user's records."""
from src.repositories.database_repository import get_db

class ExportRepository:
    def sections_for_user(self, path, user_id):
        queries = {
            "Profile": ("SELECT name,email,date_of_birth,height_cm,preferred_units,created_at FROM users WHERE user_id=?", (user_id,)),
            "Goals": ("SELECT goal_type,target_value,start_date,end_date FROM fitness_goals WHERE user_id=? ORDER BY start_date", (user_id,)),
            "Workouts": ("SELECT workout_date,workout_type,duration_min,notes FROM workouts WHERE user_id=? ORDER BY workout_date", (user_id,)),
            "Exercises": ("""SELECT w.workout_date,e.exercise_name,e.sets,e.repetitions,e.distance_km,e.load_kg
                             FROM exercise_entries e JOIN workouts w ON w.workout_id=e.workout_id
                             WHERE w.user_id=? ORDER BY w.workout_date""", (user_id,)),
            "Meals": ("SELECT meal_date,meal_type FROM meals WHERE user_id=? ORDER BY meal_date", (user_id,)),
            "Meal Items": ("""SELECT m.meal_date,m.meal_type,f.name AS food_name,mi.quantity,
                                    mi.calculated_calories
                             FROM meals m JOIN meal_items mi ON mi.meal_id=m.meal_id
                             JOIN food_items f ON f.food_id=mi.food_id
                             WHERE m.user_id=? ORDER BY m.meal_date,mi.meal_item_id""", (user_id,)),
            "Weight": ("SELECT record_date,weight_kg FROM weight_records WHERE user_id=? ORDER BY record_date", (user_id,)),
            "Water": ("SELECT record_date,amount_ml FROM water_intake_records WHERE user_id=? ORDER BY record_date", (user_id,)),
            "Sleep": ("SELECT sleep_date,bedtime,wake_up_time,duration_min FROM sleep_records WHERE user_id=? ORDER BY sleep_date", (user_id,)),
        }
        with get_db(path) as db:
            return [(title, [dict(row) for row in db.execute(sql, params)])
                    for title, (sql, params) in queries.items()]
