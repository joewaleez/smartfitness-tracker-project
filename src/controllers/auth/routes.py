from flask import Blueprint, current_app, render_template, request, redirect, url_for, session, flash
from src.models.user import User
from src.models.mailer import OutboxMailer

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            uid = User.register(current_app.config["DATABASE"], request.form.get("name", ""),
                                request.form.get("email", ""), request.form.get("password", ""))
            session.clear()
            session["user_id"] = uid
            flash("Account created successfully.", "success")
            return redirect(url_for("dashboard.dashboard"))
        except ValueError as e:
            flash(str(e), "error")
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.authenticate(current_app.config["DATABASE"], request.form.get("email", ""),
                                 request.form.get("password", ""))
        if user:
            session.clear()
            session["user_id"] = user["user_id"]
            flash("Welcome back.", "success")
            return redirect(url_for("dashboard.dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    """FR-05 step 1. The response is identical whether or not the email belongs to an account."""
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        token = User.request_reset(current_app.config["DATABASE"], email) if "@" in email else None
        if token:
            link = url_for("auth.reset_password", token=token, _external=True)
            OutboxMailer(current_app.config["MAIL_OUTBOX"]).send(
                email, "Reset your password",
                f"Open this link within 30 minutes to choose a new password:\n{link}")
        flash("If an account exists for that email, a reset link has been sent.", "success")
        return redirect(url_for("auth.login"))
    return render_template("forgot_password.html")


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    """FR-05 step 2. Tokens are single-use and expire after 30 minutes."""
    if request.method == "POST":
        try:
            if request.form.get("password") != request.form.get("confirm_password"):
                raise ValueError("The two passwords do not match.")
            User.reset_password(current_app.config["DATABASE"], token, request.form.get("password", ""))
            flash("Your password has been updated. Please log in.", "success")
            return redirect(url_for("auth.login"))
        except ValueError as e:
            flash(str(e), "error")
    return render_template("reset_password.html", token=token)
