# LogistiX WMS — Application web sécurisée (stack 3 tiers)

Application de gestion d'expéditions de la PME fictive **LogistiX** (transport & entreposage).
Développée pour la **phase 5 (développement sécurisé)** du projet fil rouge, hébergée sur la
**stack web trois tiers** (front Nginx+WAF → backend → base de données).

## Pile technique

| Tier | Rôle | Techno |
|------|------|--------|
| Front (VM `WEB-FRONT`) | Reverse proxy + WAF | Nginx + ModSecurity (CRS OWASP) |
| Backend (VM `WEB-BACK`) | Application | Python 3 / Flask + Gunicorn |
| Base (VM `WEB-DB`) | Données | MariaDB (ou SQLite en dev/tests) |

## Sécurité « by design » (exigences du brief)

- **Requêtes paramétrées** partout (aucune concaténation SQL) — voir `app/db.py`, `app/repository.py`.
- **Hachage fort et salé** des mots de passe : `bcrypt` (coût 12) — `app/security.py`.
- **Validation et échappement** des entrées/sorties : schémas de validation serveur + templates Jinja2 à auto-échappement.
- **Contrôle d'accès côté serveur** : décorateurs `@login_required` / `@role_required`, vérifiés à chaque requête.
- **Gestion propre des erreurs** : pas de stacktrace exposée, pages 400/403/404/500 génériques.
- **Pas de secret en clair ni debug** : configuration par variables d'environnement (`.env`, jamais committé), `DEBUG=False` en prod.
- **Protections complémentaires** : jetons CSRF, cookies `HttpOnly`/`Secure`/`SameSite`, en-têtes de sécurité (CSP, HSTS…), limitation du débit de connexion (anti-bruteforce), verrouillage de compte.

## Le « module sécurisé » développé (exigence phase 5)

Une **API REST authentifiée** `/api/v1/expeditions` reliée à la base, avec :
- authentification par jeton (clé API hachée en base),
- contrôle d'accès par rôle (lecture pour tous les agents, écriture pour l'encadrement),
- validation stricte des entrées, requêtes paramétrées,
- journalisation de chaque appel.

Voir `app/api.py` et les tests `tests/test_api_security.py`.

## Installation (dev local / VM backend)

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # puis éditer les secrets
python -m app.init_db              # crée le schéma + un compte admin de démo
flask --app app run                # dev uniquement
# Prod (VM WEB-BACK) :
gunicorn -w 4 -b 127.0.0.1:8000 "app:create_app()"
```

## Tests de sécurité + non-régression

```bash
pip install -r requirements-dev.txt
pytest -v
bandit -r app          # analyse statique du code (SAST)
pip-audit              # analyse des dépendances vulnérables
```

Les tests couvrent : injection SQL bloquée, XSS échappé, contrôle d'accès, hachage des mots de passe,
anti-bruteforce, et **rejeu des failles corrigées** (preuve de non-régression — phase 5).

## Correctifs avant/après (phase 5)

Voir [`SECURITE-CORRECTIFS.md`](SECURITE-CORRECTIFS.md) : chaque vulnérabilité identifiée à l'audit
(phase 3) est documentée avec le code **avant** (vulnérable) et **après** (corrigé).
