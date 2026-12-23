# Correctifs de sécurité — avant / après (phase 5)

Chaque vulnérabilité identifiée lors de l'audit (phase 3) est corrigée dans le code,
puis **rejouée** par un test de non-régression (`tests/test_non_regression.py`).

| ID | Vulnérabilité (OWASP) | Test de non-régression |
|----|-----------------------|------------------------|
| FAILLE-01 | Injection SQL sur le login (A03) | `test_nonreg_sqli_login` |
| FAILLE-02 | Injection SQL sur la recherche (A03) | `test_nonreg_sqli_search` |
| FAILLE-03 | Contrôle d'accès cassé (A01) | `test_nonreg_broken_access_control` |
| FAILLE-04 | XSS stocké (A03) | `test_nonreg_stored_xss` |
| FAILLE-05 | API sans authentification (A07) | `test_nonreg_api_auth_bypass` |
| FAILLE-06 | Mots de passe en clair / hachage faible (A02) | `test_password_is_hashed_and_salted` |

---

## FAILLE-01 & 02 — Injection SQL

**AVANT (vulnérable)** — concaténation de la saisie dans la requête :
```python
# NE JAMAIS FAIRE
sql = "SELECT * FROM users WHERE login = '" + login + "'"
cur.execute(sql)
# Saisie "admin'--" => SELECT ... WHERE login = 'admin'--'  (contourne le filtre)
```

**APRÈS (corrigé)** — requête paramétrée (`app/db.py`, `app/repository.py`) :
```python
db.query_one("SELECT ... FROM users WHERE login = ?", (login,))
```
La saisie est transmise comme **paramètre lié**, jamais interprétée comme du SQL.

---

## FAILLE-03 — Contrôle d'accès cassé

**AVANT** — contrôle fait seulement côté client (bouton masqué) :
```python
@bp.route("/expeditions/new", methods=["POST"])
def new_expedition():        # aucun contrôle serveur → tout le monde peut POSTer
    ...
```

**APRÈS** (`app/views.py`) — contrôle **côté serveur** à chaque requête :
```python
@bp.route("/expeditions/new", methods=["GET", "POST"])
@role_required("ENCADREMENT", "ADMIN")   # 403 si rôle insuffisant
def new_expedition(): ...
```

---

## FAILLE-04 — XSS stocké

**AVANT** — rendu non échappé :
```python
return "<td>" + destinataire + "</td>"   # <script>… exécuté dans le navigateur
```

**APRÈS** — templates Jinja2 à auto-échappement (`templates/expeditions.html`) :
```html
<td>{{ e.destinataire }}</td>   {# <script> rendu en &lt;script&gt; #}
```

---

## FAILLE-05 — API sans authentification

**AVANT** — endpoint ouvert.
**APRÈS** (`app/api.py`) — clé d'API obligatoire (hachée en base) + contrôle de rôle :
```python
@bp.get("/expeditions")
@require_api_key("AGENT", "ENCADREMENT", "ADMIN")
def api_list(): ...
```

---

## FAILLE-06 — Mots de passe

**AVANT** — stockés en clair ou en MD5/SHA1 non salé.
**APRÈS** (`app/security.py`) — `bcrypt` (coût 12), sel automatique par mot de passe :
```python
bcrypt.hashpw(plain.encode(), bcrypt.gensalt(12))
```

---

## Preuves d'outillage

- **Tests** : `pytest -v` → 19 tests OK (dont les 6 non-régressions ci-dessus).
- **SAST** : `bandit -r app` → 0 issue (hors faux positif de test annoté `# nosec`).
- **Dépendances** : `pip-audit` → *No known vulnerabilities found* après mise à jour
  de Flask 3.0.3 → 3.1.3 et python-dotenv 1.0.1 → 1.2.2 (vulnérabilités détectées
  puis corrigées — à capturer en avant/après dans le rapport).
