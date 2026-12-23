from __future__ import annotations

import os

from flask import Flask, render_template
from flask_wtf import CSRFProtect

from .config import Config
from .security import apply_security_headers

csrf = CSRFProtect()

def create_app(config: Config | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config or Config())

    csrf.init_app(app)

    from . import auth, views, api
    app.register_blueprint(auth.bp)
    app.register_blueprint(views.bp)
    app.register_blueprint(api.bp)

    from . import db
    app.teardown_appcontext(db.close_db)

    app.after_request(apply_security_headers)

    _register_error_handlers(app)
    return app

def _register_error_handlers(app: Flask) -> None:

    @app.errorhandler(400)
    def bad_request(_e):
        return render_template("error.html", code=400, msg="Requête invalide."), 400

    @app.errorhandler(403)
    def forbidden(_e):
        return render_template("error.html", code=403, msg="Accès refusé."), 403

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("error.html", code=404, msg="Page introuvable."), 404

    @app.errorhandler(500)
    def server_error(_e):
        app.logger.exception("Erreur interne")
        return render_template("error.html", code=500, msg="Erreur interne."), 500
