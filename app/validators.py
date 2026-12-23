from __future__ import annotations

import re

REFERENCE_RE = re.compile(r"^EXP-\d{4,8}$")
VILLE_RE = re.compile(r"^[A-Za-zÀ-ÿ '\-]{2,60}$")
STATUTS = {"PREPARATION", "EXPEDIE", "LIVRE", "ANNULE"}

class ValidationError(ValueError):
    pass

def validate_reference(value: str) -> str:
    value = (value or "").strip()
    if not REFERENCE_RE.match(value):
        raise ValidationError("Référence invalide (format attendu : EXP-123456).")
    return value

def validate_text(value: str, field: str, maxlen: int = 120) -> str:
    value = (value or "").strip()
    if not (1 <= len(value) <= maxlen):
        raise ValidationError(f"Champ « {field} » invalide (1 à {maxlen} caractères).")
    return value

def validate_ville(value: str) -> str:
    value = (value or "").strip()
    if not VILLE_RE.match(value):
        raise ValidationError("Ville invalide.")
    return value

def validate_statut(value: str) -> str:
    value = (value or "").strip().upper()
    if value not in STATUTS:
        raise ValidationError("Statut invalide.")
    return value
