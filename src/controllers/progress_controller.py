from datetime import date, timedelta
from flask import Blueprint, current_app, session, render_template, request, flash
from src.controllers.helpers import login_required
from src.models import progress

progress_bp = Blueprint("progress", __name__)

CHARTS = {
    "weight": ("Body weight over time", "kg"),
    "workouts": ("Workouts per week", "workouts"),
    "calories": ("Calorie intake vs daily target", "kcal"),
}
MIN_POINTS = 2  # fewer points than this shows an empty state instead of a misleading chart


@progress_bp.route("/progress")
@login_required
def progress_view():
    p = current_app.config["DATABASE"]
    uid = session["user_id"]
    chart = request.args.get("chart", "weight")
    if chart not in CHARTS:
        chart = "weight"
    today = date.today()
    start_str = request.args.get("start") or (today - timedelta(days=29)).isoformat()
    end_str = request.args.get("end") or today.isoformat()
    series, error = [], None
    try:
        start, end = progress.parse_range(start_str, end_str)
        if chart == "weight":
            series = progress.weight_series(p, uid, start, end)
        elif chart == "workouts":
            series = progress.workout_frequency(p, uid, start, end)
        else:
            series = progress.calories_vs_target(p, uid, start, end)
    except ValueError as e:
        error = str(e)
        flash(error, "error")
    title, unit = CHARTS[chart]
    peak = max([s["value"] for s in series] or [0]) or 1
    return render_template("progress.html", chart=chart, charts=CHARTS, title=title, unit=unit,
                           series=series, peak=peak, start=start_str, end=end_str,
                           enough_data=len([s for s in series if s["value"]]) >= MIN_POINTS,
                           error=error)
