from __future__ import annotations

from flask import Blueprint, flash, redirect, render_template, request, url_for

from . import repository as repo
from .security import current_user, login_required, role_required
from .validators import (
    ValidationError,
    validate_reference,
    validate_text,
    validate_ville,
)

bp = Blueprint("views", __name__)

@bp.route("/")
def index():
    return redirect(url_for("views.expeditions"))

@bp.route("/expeditions")
@login_required
def expeditions():
    search = request.args.get("q")
    items = repo.list_expeditions(search)
    return render_template("expeditions.html", items=items, user=current_user(), q=search or "")

@bp.route("/expeditions/new", methods=["GET", "POST"])
@role_required("ENCADREMENT", "ADMIN")
def new_expedition():
    error = None
    if request.method == "POST":
        try:
            reference = validate_reference(request.form.get("reference"))
            destinataire = validate_text(request.form.get("destinataire"), "destinataire")
            ville = validate_ville(request.form.get("ville"))
        except ValidationError as exc:
            error = str(exc)
        else:
            repo.create_expedition(reference, destinataire, ville, current_user()["login"])
            flash("Expédition créée.")
            return redirect(url_for("views.expeditions"))
    return render_template("new_expedition.html", error=error, user=current_user())
