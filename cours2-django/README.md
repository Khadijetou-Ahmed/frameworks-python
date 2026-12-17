# Cours 2 – Gestion d'une bibliothèque universitaire (Django)

TP « Django » – Master Systèmes d'Information, Université de Nouakchott. Données **fictives**.

Le compte rendu complet est dans `rapport.md`. Versions : `Compte-rendu-2.pdf` (mise en page LaTeX), `Compte-rendu-2.tex` (source LaTeX, compilable avec XeLaTeX ou sur Overleaf avec le dossier `docs/`) et `Compte-rendu-2.docx` (Word modifiable). Pour régénérer le PDF : `python latex/build.py 2` depuis la racine du dépôt.

## Installation et lancement

```bash
python -m venv venv
source venv/bin/activate            # Windows : venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed               # données fictives (idempotent)
python manage.py createsuperuser    # compte pour l'Admin
python manage.py runserver
```

- Application : http://127.0.0.1:8000/
- Administration : http://127.0.0.1:8000/admin/
- Tests : `python manage.py test` (18 tests)

Sous Windows PowerShell, si `source` n'existe pas : `venv\Scripts\Activate.ps1`.

## Architecture

```
config/                       # projet : settings.py, urls.py
bibliotheque/                 # application
├── models.py                 # Auteur, Categorie, Livre, Membre, Emprunt
├── views.py  urls.py         # vues et routes
├── admin.py                  # enregistrement dans l'Admin
├── middleware.py             # ChronometreMiddleware, JournalRequetesMiddleware
├── templates/bibliotheque/   # base.html, liste.html, detail.html, emprunts.html
├── static/bibliotheque/      # style.css
├── management/commands/seed.py
├── migrations/0001_initial.py
└── tests.py
docs/captures/                # captures d'écran de l'application
docs/schemas/                 # schémas MVT et entité-association
```

## Règles métier

- Un livre n'est empruntable que s'il reste un exemplaire disponible (`exemplaires - emprunts non rendus`).
- La date de retour ne peut pas précéder la date d'emprunt.
- ISBN et email de membre uniques.
- Auteur, catégorie, livre et membre référencés ne peuvent pas être supprimés (`PROTECT`).

## Routes

| URL | Description |
|---|---|
| `/` | Catalogue (`?q=` recherche, `?categorie=` filtre) |
| `/livres/<id>/` | Détail et formulaire d'emprunt |
| `/livres/<id>/emprunter/` | POST : emprunter |
| `/emprunts/` | Liste des emprunts |
| `/emprunts/<id>/rendre/` | POST : rendre |
| `/admin/` | Administration Django |

## Limites

Pas d'authentification des lecteurs, pas de pénalités de retard, SQLite et `DEBUG=True` (développement uniquement). Pour un déploiement : `DJANGO_SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, base PostgreSQL.
