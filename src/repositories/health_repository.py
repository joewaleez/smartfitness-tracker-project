from datetime import datetime
from src.repositories.database_repository import get_db

def add_weight(path,uid,day,weight):
    if float(weight)<=0: raise ValueError("Weight must be greater than zero.")
    with get_db(path) as db:
        db.execute("INSERT INTO weight_records(user_id,record_date,weight_kg) VALUES(?,?,?)",(uid,day,float(weight)))

def weights(path,uid):
    with get_db(path) as db:
        return [dict(x) for x in db.execute("SELECT * FROM weight_records WHERE user_id=? ORDER BY record_date DESC",(uid,))]

def add_water(path,uid,day,amount):
    if int(amount)<=0: raise ValueError("Water amount must be greater than zero.")
    with get_db(path) as db:
        db.execute("INSERT INTO water_intake_records(user_id,record_date,amount_ml) VALUES(?,?,?)",(uid,day,int(amount)))

def water_total(path,uid,day):
    with get_db(path) as db:
        row=db.execute("SELECT COALESCE(SUM(amount_ml),0) AS total FROM water_intake_records WHERE user_id=? AND record_date=?",(uid,day)).fetchone()
        return row["total"]

def add_sleep(path,uid,day,bed,wake):
    try:
        b=datetime.strptime(bed,"%H:%M"); w=datetime.strptime(wake,"%H:%M")
    except ValueError: raise ValueError("Enter sleep and wake-up times in HH:MM format.")
    mins=int((w-b).total_seconds()/60)
    if mins<=0: mins+=24*60
    if mins<=0 or mins>24*60: raise ValueError("Invalid sleep duration.")
    with get_db(path) as db:
        db.execute("INSERT INTO sleep_records(user_id,sleep_date,bedtime,wake_up_time,duration_min) VALUES(?,?,?,?,?)",
                   (uid,day,bed,wake,mins))

def sleeps(path,uid):
    with get_db(path) as db:
        return [dict(x) for x in db.execute("SELECT * FROM sleep_records WHERE user_id=? ORDER BY sleep_date DESC",(uid,))]
