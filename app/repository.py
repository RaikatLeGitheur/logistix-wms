from __future__ import annotations

from . import db

def get_user_by_login(login: str):
    return db.query_one(
        "SELECT id, login, password_hash, role, failed_attempts, locked_until "
        "FROM users WHERE login = ?",
        (login,),
    )

def register_failed_login(user_id: int, locked_until: float | None) -> None:
    db.execute(
        "UPDATE users SET failed_attempts = failed_attempts + 1, locked_until = ? "
        "WHERE id = ?",
        (locked_until, user_id),
    )

def reset_login_counters(user_id: int) -> None:
    db.execute(
        "UPDATE users SET failed_attempts = 0, locked_until = NULL WHERE id = ?",
        (user_id,),
    )

def list_expeditions(search: str | None = None) -> list:
    if search:
        like = f"%{search}%"
        return db.query(
            "SELECT id, reference, destinataire, ville, statut, created_by "
            "FROM expeditions WHERE reference LIKE ? OR destinataire LIKE ? "
            "ORDER BY id DESC",
            (like, like),
        )
    return db.query(
        "SELECT id, reference, destinataire, ville, statut, created_by "
        "FROM expeditions ORDER BY id DESC"
    )

def get_expedition(exp_id: int):
    return db.query_one(
        "SELECT id, reference, destinataire, ville, statut, created_by "
        "FROM expeditions WHERE id = ?",
        (exp_id,),
    )

def create_expedition(reference: str, destinataire: str, ville: str, created_by: str) -> int:
    return db.execute(
        "INSERT INTO expeditions (reference, destinataire, ville, statut, created_by) "
        "VALUES (?, ?, ?, 'PREPARATION', ?)",
        (reference, destinataire, ville, created_by),
    )

def update_statut(exp_id: int, statut: str) -> None:
    db.execute("UPDATE expeditions SET statut = ? WHERE id = ?", (statut, exp_id))

def get_apikey(key_hash: str):
    return db.query_one(
        "SELECT ak.id, ak.label, u.login, u.role "
        "FROM api_keys ak JOIN users u ON u.id = ak.user_id "
        "WHERE ak.key_hash = ? AND ak.active = 1",
        (key_hash,),
    )
