from flask import Blueprint,current_app,session,redirect,url_for,render_template,request
from src.controllers.helpers import login_required
from src.models.user import User
from src.models import workout, health
dashboard_bp=Blueprint("dashboard",__name__)

@dashboard_bp.route("/")
def index():
    return redirect(url_for("dashboard.dashboard") if session.get("user_id") else url_for("auth.login"))

@dashboard_bp.route("/dashboard")
@login_required
def dashboard():
    p=current_app.config["DATABASE"]; uid=session["user_id"]
    return render_template("dashboard.html",user=User.get(p,uid),workouts=workout.list_workouts(p,uid)[:5],
        water=health.water_total(p,uid,request.args.get("date") or __import__("datetime").date.today().isoformat()),
        today=request.args.get("date") or __import__("datetime").date.today().isoformat())
