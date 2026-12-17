# Cours 3 – Gestion des salles de cours (Flask + Flask-RESTful)

Compte rendu : `rapport.md`, `Compte-rendu-3.pdf` (mise en page LaTeX), `Compte-rendu-3.tex` et `Compte-rendu-3.docx`. Captures dans `docs/captures/`. Régénération du PDF : `python latex/build.py 3` depuis la racine du dépôt.

TP « Flask et Flask-RESTful » – Master Systèmes d'Information, Université de Nouakchott.
Données **fictives**.

## Besoin et règles métier

La faculté veut consulter les salles, leur capacité, leurs équipements et leur disponibilité.

| Champ | Contrainte |
|---|---|
| `code` | unique, format lettre + 2/3 chiffres (ex. `A101`) |
| `batiment` | texte, 1 à 50 caractères |
| `capacite` | entier de 1 à 500 |
| `equipements` | liste de textes (optionnel) |
| `statut` | `disponible` (défaut), `reservee`, `maintenance` |

Règle métier : **une salle réservée ne peut pas être supprimée** (409).

## Installation et lancement

```bash
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

- Interface web : http://127.0.0.1:5000/salles
- API : http://127.0.0.1:5000/api/salles
- Tests : `pytest -v`

## Architecture

```
run.py                # point d'entrée (développement) + données fictives
app/
├── __init__.py       # create_app() : fabrique d'application
├── models.py         # modèle SQLAlchemy Salle
├── services.py       # validation et règles métier (hors des routes)
├── web/              # Blueprint "salles" : pages HTML (Jinja)
├── api/              # Blueprint "api" : ressources Flask-RESTful
├── templates/        # base.html, liste.html, detail.html (héritage Jinja)
└── static/style.css
tests/test_api.py     # 13 tests (pytest)
```

**Choix techniques justifiés**
- **Blueprints** : séparation interface web / API, préfixe `/api`.
- **SQLAlchemy + SQLite** : Flask n'a pas d'ORM intégré ; SQLite suffit au volume (quelques centaines de salles) sans serveur à installer. Évolution possible vers PostgreSQL en changeant l'URI.
- **Flask-RESTful** : une classe de ressource par endpoint, méthodes `get/post/put/patch/delete`.
- **Validation dans `services.py`** et non avec `reqparse` : cette interface est dépréciée (point de vigilance du cours).
- **Application factory** : permet de créer une application de test avec une base en mémoire.

## Routes

| Méthode | Route | Description | Succès | Erreurs |
|---|---|---|---|---|
| GET | `/` | Redirige vers la liste | 302 | |
| GET | `/salles` | Liste HTML (filtre `?batiment=`) | 200 | |
| GET | `/salles/<id>` | Détail HTML | 200 | 404 |
| GET | `/api/salles` | Collection (filtres `batiment`, `statut`, `capacite_min`) | 200 | 422 |
| POST | `/api/salles` | Créer une salle | 201 | 409, 422 |
| GET | `/api/salles/<id>` | Consulter | 200 | 404 |
| PUT | `/api/salles/<id>` | Remplacer | 200 | 404, 409, 422 |
| PATCH | `/api/salles/<id>` | Modifier partiellement | 200 | 404, 409, 422 |
| DELETE | `/api/salles/<id>` | Supprimer | 204 | 404, 409 |

Format d'erreur cohérent : `{"erreur": "...", "details": {...}}`.

## Exemples de requêtes / réponses (testés)

```bash
curl http://127.0.0.1:5000/api/salles/1
# 200 {"id":1,"code":"A101","batiment":"Bâtiment A","capacite":40,"equipements":["Projecteur","Tableau blanc"],"statut":"disponible"}

curl -X POST http://127.0.0.1:5000/api/salles -H "Content-Type: application/json" \
     -d '{"code":"C301","batiment":"Bâtiment C","capacite":50}'
# 201 {"id":5,"code":"C301","batiment":"Bâtiment C","capacite":50,"equipements":[],"statut":"disponible"}

curl -X POST http://127.0.0.1:5000/api/salles -H "Content-Type: application/json" \
     -d '{"code":"C302","batiment":"Bâtiment C","capacite":0}'
# 422 {"erreur":"Données invalides","details":{"capacite":"Entier compris entre 1 et 500 attendu"}}

curl -X DELETE http://127.0.0.1:5000/api/salles/2
# 409 {"erreur":"Suppression impossible : la salle est réservée"}
```

Sous Windows PowerShell, `curl` est un alias : utiliser `curl.exe`, `Invoke-RestMethod` ou Postman.

## Limites

- Pas d'authentification ni de gestion des réservations (hors périmètre du TP).
- Les migrations ne sont pas gérées (Flask-Migrate/Alembic seraient ajoutés en production).
- Le serveur de développement ne doit pas être utilisé en production (Gunicorn/Waitress).

## Références

Documentation Flask, Werkzeug, Jinja, Flask-RESTful, Flask-SQLAlchemy.
