from datetime import date
from flask import Blueprint, current_app, session, render_template, request, redirect, url_for, flash, abort
from src.controllers.helpers import login_required
from src.models import routine

routine_bp = Blueprint("routine", __name__)

@routine_bp.route("/routines", methods=["GET", "POST"])
@login_required
def routines():
    path, uid = current_app.config["DATABASE"], session["user_id"]
    if request.method == "POST":
        exercises = []
        for i in range(20):
            exercises.append({
                "exercise_name": request.form.getlist("exercise_name")[i] if i < len(request.form.getlist("exercise_name")) else "",
                "sets": request.form.getlist("sets")[i] if i < len(request.form.getlist("sets")) else "",
                "repetitions": request.form.getlist("repetitions")[i] if i < len(request.form.getlist("repetitions")) else "",
                "distance_km": request.form.getlist("distance_km")[i] if i < len(request.form.getlist("distance_km")) else "",
                "load_kg": request.form.getlist("load_kg")[i] if i < len(request.form.getlist("load_kg")) else "",
            })
        try:
            routine.create_routine(path, uid, request.form.get("routine_name"),
                                   request.form.get("description"), exercises)
            flash("Workout routine saved.", "success")
            return redirect(url_for("routine.routines"))
        except ValueError as exc:
            flash(str(exc), "error")
    return render_template("routines.html", routines=routine.list_routines(path, uid))

@routine_bp.route("/routines/<int:routine_id>/start", methods=["POST"])
@login_required
def start_routine(routine_id):
    try:
        workout_id = routine.start_workout(current_app.config["DATABASE"], session["user_id"],
            routine_id, request.form.get("workout_date") or date.today().isoformat(),
            request.form.get("duration_min"), request.form.get("notes", ""))
        flash("Workout created from your saved routine.", "success")
        return redirect(url_for("workout.workout_exercises", wid=workout_id))
    except ValueError as exc:
        flash(str(exc), "error")
        return redirect(url_for("routine.routines"))

@routine_bp.route("/routines/<int:routine_id>/delete", methods=["POST"])
@login_required
def delete_routine(routine_id):
    if not routine.delete_routine(current_app.config["DATABASE"], session["user_id"], routine_id):
        abort(404)
    flash("Routine deleted.", "success")
    return redirect(url_for("routine.routines"))

@routine_bp.route("/personal-records")
@login_required
def personal_records():
    records = routine.personal_records(current_app.config["DATABASE"], session["user_id"])
    return render_template("personal_records.html", records=records)
