from datetime import date
from flask import Blueprint,current_app,session,render_template,request,redirect,url_for,flash
from src.controllers.helpers import login_required
from src.models import health, goal
health_bp=Blueprint("health",__name__)

@health_bp.route("/weight",methods=["GET","POST"])
@login_required
def weight():
    p=current_app.config["DATABASE"]; uid=session["user_id"]
    if request.method=="POST":
        try:
            health.add_weight(p,uid,request.form.get("record_date"),request.form.get("weight_kg"))
            flash("Weight record saved.","success"); return redirect(url_for("health.weight"))
        except (ValueError,TypeError) as e: flash(str(e),"error")
    return render_template("weight.html",items=health.weights(p,uid))

@health_bp.route("/water",methods=["GET","POST"])
@login_required
def water():
    p=current_app.config["DATABASE"]; uid=session["user_id"]; day=request.args.get("date",date.today().isoformat())
    if request.method=="POST":
        try:
            day=request.form.get("record_date"); health.add_water(p,uid,day,request.form.get("amount_ml"))
            flash("Water intake saved.","success"); return redirect(url_for("health.water",date=day))
        except (ValueError,TypeError) as e: flash(str(e),"error")
    total=health.water_total(p,uid,day)
    water_goal=goal.active_goal(p,uid,"daily_water",day)
    target=water_goal["target_value"] if water_goal else None
    remaining=max(0,round(target-total)) if target is not None else None
    return render_template("water.html",day=day,total=total,target=target,remaining=remaining)

@health_bp.route("/sleep",methods=["GET","POST"])
@login_required
def sleep():
    p=current_app.config["DATABASE"]; uid=session["user_id"]
    if request.method=="POST":
        try:
            health.add_sleep(p,uid,request.form.get("sleep_date"),request.form.get("bedtime"),request.form.get("wake_up_time"))
            flash("Sleep record saved.","success"); return redirect(url_for("health.sleep"))
        except (ValueError,TypeError) as e: flash(str(e),"error")
    return render_template("sleep.html",items=health.sleeps(p,uid))
