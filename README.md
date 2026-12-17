# Frameworks Python – Travaux à domicile

Master Systèmes d'Information – Université de Nouakchott (Dr Cheikh Ahmed Telmoud), année 2026-2027.

| Dossier | Sujet | Type | Statut |
|---|---|---|---|
| `cours1-architecture/` | Analyse architecturale d'un système d'information universitaire | Compte rendu (schémas) | ✅ |
| `cours2-django/` | Gestion d'une bibliothèque universitaire (Django) | Compte rendu + application | ✅ |
| `cours3-flask/` | Gestion des salles de cours (Flask + Flask-RESTful) | Application + tests + compte rendu | ✅ |
| `cours4-fastapi/` | API de gestion des notes (FastAPI) | Application + tests + compte rendu | ✅ |

Chaque dossier contient son propre `README.md` (installation, lancement, tests) et un compte rendu au format PDF (`Compte-rendu-N.pdf`, avec sa source `.tex` et une version Word).

## Lancer un TP (résumé)

| TP | Commandes (après `python -m venv venv`, activation et `pip install -r requirements.txt`) | Adresse |
|---|---|---|
| 2 – Django | `python manage.py migrate && python manage.py seed && python manage.py runserver` | http://127.0.0.1:8000/ |
| 3 – Flask | `python run.py` | http://127.0.0.1:5000/salles |
| 4 – FastAPI | `uvicorn app.main:app --reload` | http://127.0.0.1:8000/docs |

Tests : `pytest -v` (TP 3 et 4), `python manage.py test` (TP 2).

Le dossier `latex/` contient le préambule et le script de mise en page LaTeX des comptes rendus 1 à 4 (`python latex/build.py N`, avec N = 1, 2, 3 ou 4).

Toutes les données sont fictives.
