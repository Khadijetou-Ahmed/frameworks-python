# Cours 4 – API de gestion des notes (FastAPI)

Compte rendu : `rapport.md`, `Compte-rendu-4.pdf` (mise en page LaTeX), `Compte-rendu-4.tex` et `Compte-rendu-4.docx`. Régénération du PDF : `python latex/build.py 4` depuis la racine du dépôt.

TP « FastAPI et les API modernes » – Master Systèmes d'Information, Université de Nouakchott.
Toutes les données sont **fictives** (stockage en mémoire).

## Installation et lancement

```bash
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- Swagger UI : http://127.0.0.1:8000/docs  (captures dans `docs/captures/`)
- ReDoc : http://127.0.0.1:8000/redoc
- Schéma OpenAPI : http://127.0.0.1:8000/openapi.json

## Architecture

```
app/
├── main.py          # application FastAPI + inclusion des routeurs
├── schemas.py       # modèles Pydantic (validation entrées/sorties)
├── store.py         # stockage en mémoire + données fictives
├── dependencies.py  # injection de dépendances (pagination, étudiant existant)
└── routers/         # APIRouter : etudiants, modules, notes
tests/test_api.py    # 13 scénarios de test (pytest)
```

## Tableau des routes

| Méthode | Route | Description | Succès | Erreurs |
|---|---|---|---|---|
| GET | `/etudiants` | Lister (filtre `filiere`, pagination) | 200 | 422 |
| POST | `/etudiants` | Créer un étudiant | 201 | 409, 422 |
| GET | `/etudiants/{id}` | Consulter | 200 | 404 |
| PUT | `/etudiants/{id}` | Remplacer | 200 | 404, 422 |
| PATCH | `/etudiants/{id}` | Modifier partiellement | 200 | 404, 422 |
| DELETE | `/etudiants/{id}` | Supprimer | 204 | 404, 409 |
| GET | `/etudiants/{id}/notes` | Notes d'un étudiant | 200 | 404 |
| GET | `/etudiants/{id}/moyenne` | Moyenne pondérée + mention | 200 | 404 |
| GET | `/modules` | Lister les modules | 200 | |
| POST | `/modules` | Créer un module | 201 | 409, 422 |
| GET | `/modules/{code}` | Consulter | 200 | 404 |
| DELETE | `/modules/{code}` | Supprimer | 204 | 404, 409 |
| GET | `/notes` | Lister (filtre `module_code`) | 200 | |
| POST | `/notes` | Enregistrer une note | 201 | 404, 409, 422 |
| GET | `/notes/{id}` | Consulter | 200 | 404 |
| PATCH | `/notes/{id}` | Corriger la valeur | 200 | 404, 422 |
| DELETE | `/notes/{id}` | Supprimer | 204 | 404 |

## Règles de validation

- **Note** : `0 ≤ valeur ≤ 20` ; session `normale` ou `rattrapage`.
- **Module** : code au format `ABC123`, coefficient `0 < c ≤ 10`.
- **Étudiant** : nom/prénom 2–50 caractères, email au bon format, filiere obligatoire.
- **Identifiants valides** : étudiant et module doivent exister (404 sinon).
- **Cohérence** : pas de doublon de note (409), pas de suppression d'un étudiant ou module référencé (409).

## Scénarios de test (`pytest -v`)

| Scénario | Résultat attendu |
|---|---|
| Note = 20.5 ou -1 | 422 |
| Email invalide | 422 |
| Étudiant 999 | 404 |
| Note en double (même étudiant, module, session) | 409 |
| Module inconnu | 404 |
| Moyenne de l'étudiant 1 : (15×3 + 12,5×2) / 5 | 14,0 |
| Supprimer un étudiant ayant des notes | 409 |
| Code module `abc` | 422 |

## Concepts du cours mis en œuvre

Typage + Pydantic (validation) · `APIRouter` (organisation) · `Depends` (injection de dépendances, utilisée aussi pour remplacer le stockage dans les tests) · `response_model` (filtrage des sorties) · OpenAPI/Swagger générés automatiquement · routes en `def` car le stockage est synchrone (pas de pilote asynchrone).
