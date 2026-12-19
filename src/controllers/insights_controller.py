from datetime import date, timedelta
from flask import Blueprint, current_app, session, render_template
from src.controllers.helpers import login_required
from src.models import routine

insights_bp = Blueprint("insights", __name__)

@insights_bp.route("/weekly-summary")
@login_required
def weekly_summary():
    today = date.today()
    start = today - timedelta(days=6)
    data = routine.weekly_summary(current_app.config["DATABASE"], session["user_id"],
                                  start.isoformat(), today.isoformat())
    data["sleep_hours"] = round(data.pop("sleep_min") / 60, 1)
    return render_template("weekly_summary.html", data=data, start=start, end=today)
