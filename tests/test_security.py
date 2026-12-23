from app.security import hash_password, verify_password
from app import repository as repo


def test_password_is_hashed_and_salted():
    h1 = hash_password("Secret123!")
    h2 = hash_password("Secret123!")
    assert h1 != "Secret123!"
    assert h1 != h2
    assert verify_password("Secret123!", h1)
    assert not verify_password("mauvais", h1)


def test_sql_injection_is_neutralised(app):
    with app.app_context():
        rows = repo.list_expeditions("' OR '1'='1")
        assert rows == []


def test_login_required_redirects(client):
    resp = client.get("/expeditions")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_agent_cannot_access_creation(client, login):
    login(client, "t.rossi", "Agent#Demo2026!")
    resp = client.get("/expeditions/new")
    assert resp.status_code == 403


def test_generic_error_on_bad_credentials(client):
    resp = client.post("/login", data={"login": "inconnu", "password": "x"})
    assert b"Identifiants invalides" in resp.data
    assert b"existe pas" not in resp.data


def test_xss_payload_is_escaped(client, app, login):
    with app.app_context():
        repo.create_expedition("EXP-200002", "<script>alert(1)</script>", "Paris", "admin")
    login(client, "admin", "Admin#Demo2026!")
    resp = client.get("/expeditions")
    assert b"<script>alert(1)</script>" not in resp.data
    assert b"&lt;script&gt;" in resp.data
