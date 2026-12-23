import os
import tempfile

import pytest

from app import create_app
from app.config import TestConfig
from app import db as _db
from app.init_db import SCHEMA
from app.security import generate_api_key, hash_api_key, hash_password

@pytest.fixture()
def app():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    class Cfg(TestConfig):
        DATABASE_URL = f"sqlite:///{path}"

    application = create_app(Cfg())
    with application.app_context():
        conn = _db.get_db()
        conn.executescript(SCHEMA)
        conn.commit()
        _db.execute("INSERT INTO users (login,password_hash,role) VALUES (?,?,?)",
                    ("admin", hash_password("Admin#Demo2026!"), "ADMIN"))
        uid_chef = _db.execute("INSERT INTO users (login,password_hash,role) VALUES (?,?,?)",
                               ("f.lefebvre", hash_password("Chef#Demo2026!"), "ENCADREMENT"))
        _db.execute("INSERT INTO users (login,password_hash,role) VALUES (?,?,?)",
                    ("t.rossi", hash_password("Agent#Demo2026!"), "AGENT"))
        application.config["_API_KEY"] = generate_api_key()
        _db.execute("INSERT INTO api_keys (user_id,label,key_hash) VALUES (?,?,?)",
                    (uid_chef, "test", hash_api_key(application.config["_API_KEY"])))
        _db.execute("INSERT INTO expeditions (reference,destinataire,ville,statut,created_by) "
                    "VALUES (?,?,?,?,?)",
                    ("EXP-100001", "Carrefour Supply", "Lille", "EXPEDIE", "f.lefebvre"))

    yield application
    os.remove(path)

@pytest.fixture()
def client(app):
    return app.test_client()

@pytest.fixture()
def login():
    def _login(client, login_name, password):
        return client.post("/login", data={"login": login_name, "password": password},
                           follow_redirects=True)
    return _login
