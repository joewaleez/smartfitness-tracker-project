from flask import Blueprint, current_app, session, redirect, url_for, flash, render_template, request
from src.controllers.helpers import login_required
from src.models.user import User
from src.models import goal

account_bp = Blueprint("account", __name__)


@account_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    p, uid = current_app.config["DATABASE"], session["user_id"]
    if request.method == "POST":
        try:
            User.update(p, uid, request.form.get("name", ""), request.form.get("date_of_birth"),
                        request.form.get("height_cm"), request.form.get("preferred_units", "metric"))
            flash("Profile updated.", "success")
            return redirect(url_for("account.profile"))
        except (ValueError, TypeError) as e:
            flash(str(e), "error")
    return render_template("profile.html", user=User.get(p, uid), bmi=User.bmi(p, uid))


@account_bp.route("/goals", methods=["GET", "POST"])
@login_required
def goals():
    p, uid = current_app.config["DATABASE"], session["user_id"]
    if request.method == "POST":
        try:
            goal.add_goal(p, uid, request.form.get("goal_type"), request.form.get("target_value"),
                          request.form.get("start_date"), request.form.get("end_date"))
            flash("Goal saved.", "success")
            return redirect(url_for("account.goals"))
        except (ValueError, TypeError) as e:
            flash(str(e), "error")
    return render_template("goals.html", goals=goal.goals(p, uid))


@account_bp.route("/goals/<int:goal_id>/update", methods=["POST"])
@login_required
def update_goal(goal_id):
    p, uid = current_app.config["DATABASE"], session["user_id"]
    try:
        goal.update_goal(p, uid, goal_id, request.form.get("target_value"), request.form.get("end_date"))
        flash("Goal updated.", "success")
    except (ValueError, TypeError) as e:
        flash(str(e), "error")
    return redirect(url_for("account.goals"))
