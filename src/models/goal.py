from src.models.database import get_db

def add_goal(path,uid,kind,value,start,end=None):
    allowed={"daily_calories","weekly_workouts","target_weight","daily_water"}
    if kind not in allowed or float(value)<=0: raise ValueError("Choose a valid goal and a positive target.")
    with get_db(path) as db:
        db.execute("INSERT INTO fitness_goals(user_id,goal_type,target_value,start_date,end_date) VALUES(?,?,?,?,?)",
                   (uid,kind,float(value),start,end or None))

def goals(path,uid):
    with get_db(path) as db: return [dict(x) for x in db.execute("SELECT * FROM fitness_goals WHERE user_id=? ORDER BY goal_id DESC",(uid,))]
