from datetime import date
from flask import Blueprint,current_app,session,render_template,request,redirect,url_for,flash,abort
from src.controllers.helpers import login_required
from src.models import workout
workout_bp=Blueprint("workout",__name__)

@workout_bp.route("/workouts",methods=["GET","POST"])
@login_required
def workouts():
    p=current_app.config["DATABASE"]; uid=session["user_id"]
    if request.method=="POST":
        try:
            workout.add_workout(p,uid,request.form.get("workout_date"),request.form.get("workout_type",""),request.form.get("duration_min"),request.form.get("notes",""))
            flash("Workout saved.","success"); return redirect(url_for("workout.workouts"))
        except (ValueError,TypeError) as e: flash(str(e),"error")
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()
    workout_type = request.args.get("workout_type", "").strip()
    filter_error = None
    try:
        if start_date:
            date.fromisoformat(start_date)
        if end_date:
            date.fromisoformat(end_date)
        if start_date and end_date and start_date > end_date:
            raise ValueError("Start date cannot be after end date.")
    except ValueError:
        filter_error = "Enter valid dates and ensure the start date is not after the end date."
        start_date = end_date = ""
    all_workouts = workout.list_workouts(p, uid)
    workout_types = sorted({item["workout_type"] for item in all_workouts})
    filtered = workout.list_workouts(p, uid, start_date or None, end_date or None, workout_type or None)
    return render_template("workouts.html", workouts=filtered, workout_types=workout_types,
                           start_date=start_date, end_date=end_date, workout_type=workout_type,
                           filter_error=filter_error,
                           filters_applied=bool(start_date or end_date or workout_type))

@workout_bp.route("/workouts/<int:wid>/edit",methods=["GET","POST"])
@login_required
def edit_workout(wid):
    p=current_app.config["DATABASE"]; uid=session["user_id"]; item=workout.get_workout(p,uid,wid)
    if not item: abort(404)
    if request.method=="POST":
        try:
            workout.update_workout(p,uid,wid,request.form.get("workout_date"),request.form.get("workout_type",""),request.form.get("duration_min"),request.form.get("notes",""))
            flash("Workout updated.","success"); return redirect(url_for("workout.workouts"))
        except (ValueError,TypeError) as e: flash(str(e),"error")
    return render_template("edit_workout.html",item=item)

@workout_bp.route("/workouts/<int:wid>/delete",methods=["POST"])
@login_required
def delete_workout(wid):
    if not workout.delete_workout(current_app.config["DATABASE"],session["user_id"],wid): abort(404)
    flash("Workout deleted.","success"); return redirect(url_for("workout.workouts"))

@workout_bp.route("/workouts/<int:wid>/exercises",methods=["GET","POST"])
@login_required
def workout_exercises(wid):
    p=current_app.config["DATABASE"]; uid=session["user_id"]
    if not workout.get_workout(p,uid,wid): abort(404)
    if request.method=="POST":
        try:
            workout.add_exercise(p,uid,wid,request.form.get("exercise_name",""),request.form.get("sets"),request.form.get("repetitions"),request.form.get("distance_km"),request.form.get("load_kg"))
            flash("Exercise added.","success"); return redirect(url_for("workout.workout_exercises",wid=wid))
        except (ValueError,TypeError) as e: flash(str(e),"error")
    return render_template("exercises.html",wid=wid,items=workout.exercises(p,uid,wid))
