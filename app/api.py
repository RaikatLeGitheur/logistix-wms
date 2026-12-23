from __future__ import annotations

import functools

from flask import Blueprint, current_app, g, jsonify, request

from . import repository as repo
from .security import hash_api_key
from .validators import (
    ValidationError,
    validate_reference,
    validate_statut,
    validate_text,
    validate_ville,
)

bp = Blueprint("api", __name__, url_prefix="/api/v1")

def _unauthorized():
    return jsonify(error="unauthorized"), 401

def require_api_key(*allowed_roles: str):
    def decorator(view):
        @functools.wraps(view)
        def wrapped(*args, **kwargs):
            provided = request.headers.get("X-API-Key", "")
            if not provided:
                return _unauthorized()
            record = repo.get_apikey(hash_api_key(provided))
            if record is None:
                current_app.logger.warning("API: clé invalide depuis %s", request.remote_addr)
                return _unauthorized()
            if allowed_roles and record["role"] not in allowed_roles:
                return jsonify(error="forbidden"), 403
            g.api_identity = {"login": record["login"], "role": record["role"]}
            current_app.logger.info("API %s par %s", request.path, record["login"])
            return view(*args, **kwargs)
        return wrapped
    return decorator

@bp.get("/expeditions")
@require_api_key("AGENT", "ENCADREMENT", "ADMIN")
def api_list():
    rows = repo.list_expeditions(request.args.get("q"))
    return jsonify([dict(r) for r in rows])

@bp.get("/expeditions/<int:exp_id>")
@require_api_key("AGENT", "ENCADREMENT", "ADMIN")
def api_get(exp_id: int):
    row = repo.get_expedition(exp_id)
    if row is None:
        return jsonify(error="not_found"), 404
    return jsonify(dict(row))

@bp.post("/expeditions")
@require_api_key("ENCADREMENT", "ADMIN")
def api_create():
    data = request.get_json(silent=True) or {}
    try:
        reference = validate_reference(data.get("reference"))
        destinataire = validate_text(data.get("destinataire"), "destinataire")
        ville = validate_ville(data.get("ville"))
    except ValidationError as exc:
        return jsonify(error="validation", detail=str(exc)), 400
    new_id = repo.create_expedition(reference, destinataire, ville, g.api_identity["login"])
    return jsonify(id=new_id, reference=reference), 201

@bp.patch("/expeditions/<int:exp_id>")
@require_api_key("ENCADREMENT", "ADMIN")
def api_update_statut(exp_id: int):
    data = request.get_json(silent=True) or {}
    try:
        statut = validate_statut(data.get("statut"))
    except ValidationError as exc:
        return jsonify(error="validation", detail=str(exc)), 400
    if repo.get_expedition(exp_id) is None:
        return jsonify(error="not_found"), 404
    repo.update_statut(exp_id, statut)
    return jsonify(id=exp_id, statut=statut)
