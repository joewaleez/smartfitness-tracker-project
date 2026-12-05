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
    return render_template("workouts.html",workouts=workout.list_workouts(p,uid))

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
