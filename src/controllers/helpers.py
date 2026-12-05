from functools import wraps
from flask import session, redirect, url_for, flash


def login_required(fn):
    @wraps(fn)
    def wrapped(*a,**kw):
        if "user_id" not in session:
            flash("Please log in first.","error"); return redirect(url_for("auth.login"))
        return fn(*a,**kw)
    return wrapped
