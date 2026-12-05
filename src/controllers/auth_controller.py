from flask import Blueprint, current_app, render_template, request, redirect, url_for, session, flash
from src.models.user import User
auth_bp=Blueprint("auth",__name__)

@auth_bp.route("/register",methods=["GET","POST"])
def register():
    if request.method=="POST":
        try:
            uid=User.register(current_app.config["DATABASE"],request.form.get("name",""),request.form.get("email",""),request.form.get("password",""))
            session.clear(); session["user_id"]=uid
            flash("Account created successfully.","success"); return redirect(url_for("dashboard.dashboard"))
        except ValueError as e: flash(str(e),"error")
    return render_template("register.html")

@auth_bp.route("/login",methods=["GET","POST"])
def login():
    if request.method=="POST":
        user=User.authenticate(current_app.config["DATABASE"],request.form.get("email",""),request.form.get("password",""))
        if user:
            session.clear(); session["user_id"]=user["user_id"]
            flash("Welcome back.","success"); return redirect(url_for("dashboard.dashboard"))
        flash("Invalid email or password.","error")
    return render_template("login.html")

@auth_bp.route("/logout",methods=["POST"])
def logout():
    session.clear(); flash("You have been logged out.","success")
    return redirect(url_for("auth.login"))
