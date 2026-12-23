from __future__ import annotations

import sqlite3

from flask import current_app, g

def _sqlite_path() -> str:
    url = current_app.config["DATABASE_URL"]
    if url.startswith("sqlite:///"):
        return url[len("sqlite:///"):]
    raise RuntimeError("Connecteur non-SQLite : brancher MariaDB en prod.")

def get_db() -> sqlite3.Connection:
    if "db" not in g:
        conn = sqlite3.connect(_sqlite_path())
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        g.db = conn
    return g.db

def close_db(_exc=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()

def query(sql: str, params: tuple = ()) -> list[sqlite3.Row]:
    cur = get_db().execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    return rows

def query_one(sql: str, params: tuple = ()):
    cur = get_db().execute(sql, params)
    row = cur.fetchone()
    cur.close()
    return row

def execute(sql: str, params: tuple = ()) -> int:
    db = get_db()
    cur = db.execute(sql, params)
    db.commit()
    last = cur.lastrowid
    cur.close()
    return last
