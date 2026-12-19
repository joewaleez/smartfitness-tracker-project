from src.repositories.database_repository import get_db

def add_workout(path,uid,day,kind,duration,notes):
    if not day or not kind.strip() or int(duration)<=0: raise ValueError("Date, workout type and positive duration are required.")
    with get_db(path) as db:
        cur=db.execute("INSERT INTO workouts(user_id,workout_date,workout_type,duration_min,notes) VALUES(?,?,?,?,?)",
          (uid,day,kind.strip(),int(duration),notes.strip()[:500]))
        return cur.lastrowid

def list_workouts(path, uid, start_date=None, end_date=None, workout_type=None):
    """Return an owner's workout history with optional date-range and type filters (FR-10)."""
    clauses = ["user_id=?"]
    params = [uid]
    if start_date:
        clauses.append("workout_date>=?")
        params.append(start_date)
    if end_date:
        clauses.append("workout_date<=?")
        params.append(end_date)
    if workout_type:
        clauses.append("LOWER(workout_type)=LOWER(?)")
        params.append(workout_type.strip())
    sql = "SELECT * FROM workouts WHERE " + " AND ".join(clauses) + " ORDER BY workout_date DESC,workout_id DESC"
    with get_db(path) as db:
        return [dict(x) for x in db.execute(sql, params)]

def get_workout(path,uid,wid):
    with get_db(path) as db:
        row=db.execute("SELECT * FROM workouts WHERE workout_id=? AND user_id=?",(wid,uid)).fetchone()
        return dict(row) if row else None

def update_workout(path,uid,wid,day,kind,duration,notes):
    if not day or not kind.strip() or int(duration)<=0: raise ValueError("Enter a valid date, type and positive duration.")
    with get_db(path) as db:
        cur=db.execute("UPDATE workouts SET workout_date=?,workout_type=?,duration_min=?,notes=? WHERE workout_id=? AND user_id=?",
          (day,kind.strip(),int(duration),notes.strip()[:500],wid,uid))
        return cur.rowcount>0

def delete_workout(path,uid,wid):
    with get_db(path) as db:
        cur=db.execute("DELETE FROM workouts WHERE workout_id=? AND user_id=?",(wid,uid))
        return cur.rowcount>0

def add_exercise(path,uid,wid,name,sets,reps,distance,load):
    if not name.strip(): raise ValueError("Exercise name is required.")
    vals=[sets,reps,distance,load]
    for v in vals:
        if v not in (None,"") and float(v)<0: raise ValueError("Exercise values cannot be negative.")
    with get_db(path) as db:
        owner=db.execute("SELECT 1 FROM workouts WHERE workout_id=? AND user_id=?",(wid,uid)).fetchone()
        if not owner: raise ValueError("Workout not found.")
        db.execute("""INSERT INTO exercise_entries(workout_id,exercise_name,sets,repetitions,distance_km,load_kg)
          VALUES(?,?,?,?,?,?)""",(wid,name.strip(),int(sets) if sets else None,int(reps) if reps else None,
          float(distance) if distance else None,float(load) if load else None))

def exercises(path,uid,wid):
    with get_db(path) as db:
        return [dict(x) for x in db.execute("""SELECT e.* FROM exercise_entries e JOIN workouts w
          ON e.workout_id=w.workout_id WHERE w.user_id=? AND w.workout_id=?""",(uid,wid))]
