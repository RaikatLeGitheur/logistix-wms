from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

def _bool(name: str, default: str = "0") -> bool:
    return os.environ.get(name, default) == "1"

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-not-for-prod")
    DEBUG = _bool("FLASK_DEBUG")

    DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///logistix_wms.db")

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE", "1")
    PERMANENT_SESSION_LIFETIME = 3600

    WTF_CSRF_TIME_LIMIT = 3600

    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_SECONDS = 300

class TestConfig(Config):
    TESTING = True
    SECRET_KEY = os.urandom(16).hex()
    DATABASE_URL = "sqlite:///:memory:"
    SESSION_COOKIE_SECURE = False
    WTF_CSRF_ENABLED = False
