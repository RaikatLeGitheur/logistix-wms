from __future__ import annotations

import os

from . import create_app
from . import db as _db
from .config import Config
from .security import generate_api_key, hash_api_key, hash_password

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    login TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('AGENT','ENCADREMENT','ADMIN')),
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    locked_until REAL
);
CREATE TABLE IF NOT EXISTS expeditions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference TEXT UNIQUE NOT NULL,
    destinataire TEXT NOT NULL,
    ville TEXT NOT NULL,
    statut TEXT NOT NULL DEFAULT 'PREPARATION',
    created_by TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS api_keys (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    label TEXT NOT NULL,
    key_hash TEXT UNIQUE NOT NULL,
    active INTEGER NOT NULL DEFAULT 1
);
"""

def init(seed: bool = True) -> dict:
    app = create_app(Config())
    created = {}
    with app.app_context():
        db = _db.get_db()
        db.executescript(SCHEMA)
        db.commit()
        if seed and _db.query_one("SELECT COUNT(*) c FROM users")["c"] == 0:
            admin_pw = os.environ.get("DEMO_ADMIN_PW", "Admin#Demo2026!")
            chef_pw = os.environ.get("DEMO_CHEF_PW", "Chef#Demo2026!")
            agent_pw = os.environ.get("DEMO_AGENT_PW", "Agent#Demo2026!")
            uid_admin = _db.execute(
                "INSERT INTO users (login, password_hash, role) VALUES (?,?,?)",
                ("admin", hash_password(admin_pw), "ADMIN"),
            )
            _db.execute(
                "INSERT INTO users (login, password_hash, role) VALUES (?,?,?)",
                ("f.lefebvre", hash_password(chef_pw), "ENCADREMENT"),
            )
            _db.execute(
                "INSERT INTO users (login, password_hash, role) VALUES (?,?,?)",
                ("t.rossi", hash_password(agent_pw), "AGENT"),
            )
            api_key = generate_api_key()
            _db.execute(
                "INSERT INTO api_keys (user_id, label, key_hash) VALUES (?,?,?)",
                (uid_admin, "cle-demo-admin", hash_api_key(api_key)),
            )
            _db.execute(
                "INSERT INTO expeditions (reference, destinataire, ville, statut, created_by) "
                "VALUES (?,?,?,?,?)",
                ("EXP-100001", "Carrefour Supply", "Lille", "EXPEDIE", "f.lefebvre"),
            )
            created = {"api_key_demo": api_key}
    return created

if __name__ == "__main__":
    info = init()
    print("Base initialisée.")
    if info.get("api_key_demo"):
        print("Clé d'API de démo (à noter, affichée une seule fois) :")
        print("  " + info["api_key_demo"])
