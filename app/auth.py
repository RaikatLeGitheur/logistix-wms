from __future__ import annotations

import time

from flask import Blueprint, current_app, redirect, render_template, request, session, url_for

from . import repository as repo
from .security import verify_password

bp = Blueprint("auth", __name__)

@bp.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        login_name = (request.form.get("login") or "").strip()
        password = request.form.get("password") or ""
        user = repo.get_user_by_login(login_name)

        now = time.time()
        if user and user["locked_until"] and now < user["locked_until"]:
            error = "Compte temporairement verrouillé. Réessayez plus tard."
        elif user and verify_password(password, user["password_hash"]):
            repo.reset_login_counters(user["id"])
            session.clear()
            session["user"] = {"id": user["id"], "login": user["login"], "role": user["role"]}
            session.permanent = True
            return redirect(url_for("views.expeditions"))
        else:
            error = "Identifiants invalides."
            if user:
                attempts = user["failed_attempts"] + 1
                locked = now + current_app.config["LOCKOUT_SECONDS"] \
                    if attempts >= current_app.config["MAX_LOGIN_ATTEMPTS"] else None
                repo.register_failed_login(user["id"], locked)
        time.sleep(0.3)
    return render_template("login.html", error=error)

@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
