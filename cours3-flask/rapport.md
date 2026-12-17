---
title: "Compte rendu 3 – Gestion des salles de cours avec Flask et Flask-RESTful"
subtitle: "Introduction aux frameworks Python – Cours 3 : Flask et les microframeworks web"
author: "Khadijetou Ahmed – Matricule C21293"
date: "Décembre 2026"
lang: fr
---

**Master Systèmes d'Information – Département d'Informatique**
Faculté des Sciences et Techniques, Université de Nouakchott – Année universitaire 2026-2027
Enseignant : Dr Cheikh Ahmed Telmoud

# Résumé

Ce compte rendu présente une petite application de gestion des salles de cours réalisée avec Flask. L'application propose une interface web de consultation (pages HTML générées avec Jinja) et une API REST complète (Flask-RESTful) permettant de lister, consulter, créer, modifier et supprimer des salles. Les données sont stockées dans une base SQLite via SQLAlchemy. La validation des données et les règles métier sont isolées dans un module dédié, et l'application est testée par 13 tests automatisés. Le rapport décrit le besoin, l'architecture, les choix techniques justifiés, les routes, des exemples de requêtes et de réponses réellement exécutés, ainsi que les limites de la solution.

**Mots-clés** : Flask, Blueprint, Flask-RESTful, API REST, SQLAlchemy, validation, tests.

# Introduction

Le cours 3 présente Flask comme un microframework WSGI léger et extensible : il fournit le routage, l'objet requête/réponse et le moteur de templates, et laisse le développeur choisir les autres composants (base de données, validation, extensions d'API).

**Objectif.** Créer une application de gestion des salles de cours avec Flask, puis exposer une ressource `/api/salles` avec Flask-RESTful.

**Travail réalisé** (selon les consignes) : définition du besoin et des règles métier ; application organisée en modules avec des Blueprints ; consultation des salles en interface web ; API permettant de lister, consulter et créer une salle, complétée par la modification et la suppression ; tests des endpoints.

**Environnement.** Python 3.13, Flask 3.1, Flask-SQLAlchemy 3.1, Flask-RESTful 0.3.10, pytest. Les données sont fictives.

**Plan.** Besoin et règles métier, architecture, choix techniques, routes et méthodes, exemples de requêtes et captures, tests, limites, conclusion, références.

# Besoin et règles métier

**Besoin.** La faculté veut consulter les salles de cours, leur capacité, leurs équipements et leur disponibilité.

| Champ | Contrainte |
|--------|------------------------|
| `code` | unique ; une lettre majuscule suivie de 2 ou 3 chiffres (ex. `A101`) |
| `batiment` | texte de 1 à 50 caractères |
| `capacite` | entier de 1 à 500 |
| `equipements` | liste de textes non vides (optionnelle) |
| `statut` | `disponible` (par défaut), `reservee` ou `maintenance` |

**Règles métier.**

- Le code d'une salle est unique (conflit : 409).
- Une salle **réservée** ne peut pas être supprimée (conflit : 409).
- Les champs inconnus sont refusés, ce qui évite d'enregistrer des données non prévues.

# Architecture

```
run.py                # point d'entrée (développement) + données fictives
app/
├── __init__.py       # create_app() : fabrique d'application
├── models.py         # modèle SQLAlchemy Salle
├── services.py       # validation et règles métier (hors des routes)
├── web/              # Blueprint "salles" : pages HTML (Jinja)
├── api/              # Blueprint "api" : ressources Flask-RESTful
├── templates/        # base.html, liste.html, detail.html
└── static/style.css
tests/test_api.py     # 13 tests (pytest)
```

| Module | Responsabilité |
|---|---|
| `app/__init__.py` | Fabrique `create_app()` : configuration, initialisation de la base, enregistrement des deux Blueprints (l'API avec le préfixe `/api`). |
| `models.py` | Modèle `Salle` (colonnes, méthode `to_dict()` qui produit la représentation JSON). |
| `services.py` | Fonction `valider()`, contrôle d'unicité du code, règle de suppression, données de démonstration. |
| `web/` | Pages HTML : liste filtrable par bâtiment, détail d'une salle. |
| `api/` | Classes `SalleListe` et `SalleDetail` (une classe par endpoint). |

**Flux d'une requête API** : la requête arrive sur le Blueprint `api` ; la méthode de la ressource (par exemple `post`) appelle `valider()` ; en cas d'erreur elle renvoie 422 ; sinon elle vérifie l'unicité du code (409), enregistre via SQLAlchemy et renvoie 201 avec la salle créée.

# Choix techniques justifiés

| Choix | Justification |
|---|---|
| **Blueprints** (`salles` et `api`) | Séparent l'interface web de l'API et permettent le préfixe `/api` sans mélanger les routes. Recommandé par le cours pour modulariser sans imposer une architecture complète. |
| **Application factory** (`create_app`) | Permet de créer une application de test avec une base en mémoire, donc des tests indépendants. |
| **SQLAlchemy + SQLite** | Flask n'a pas d'ORM intégré. SQLite suffit au volume (quelques centaines de salles) et ne demande aucun serveur. Passer à PostgreSQL ne nécessite que de changer l'URI de connexion. |
| **Flask-RESTful** | Une classe de ressource par endpoint, avec une méthode par verbe HTTP (`get`, `post`, `put`, `patch`, `delete`) : le code reflète directement la notion de ressource REST. |
| **Validation dans `services.py`** | L'interface `reqparse` de Flask-RESTful est dépréciée (point de vigilance du cours). La validation manuelle reste simple, testable et indépendante des routes. |
| **Format d'erreur unique** `{"erreur": ..., "details": ...}` | Les clients de l'API traitent toutes les erreurs de la même manière. |
| **Codes de statut précis** (201, 204, 404, 409, 422) | Le client distingue une ressource absente, un conflit de données et une donnée invalide. |

# Routes et méthodes

| Méthode | Route | Description | Succès | Erreurs |
|----|--------------|--------------------|----|------------|
| GET | `/` | Redirige vers la liste | 302 | |
| GET | `/salles` | Liste HTML (filtre `?batiment=`) | 200 | |
| GET | `/salles/<id>` | Détail HTML | 200 | 404 |
| GET | `/api/salles` | Collection (filtres `batiment`, `statut`, `capacite_min`) | 200 | 422 |
| POST | `/api/salles` | Créer une salle | 201 | 409, 422 |
| GET | `/api/salles/<id>` | Consulter | 200 | 404 |
| PUT | `/api/salles/<id>` | Remplacer entièrement | 200 | 404, 409, 422 |
| PATCH | `/api/salles/<id>` | Modifier partiellement | 200 | 404, 409, 422 |
| DELETE | `/api/salles/<id>` | Supprimer | 204 | 404, 409 |

**Différence entre PUT et PATCH.** `PUT` remplace la salle : les champs obligatoires doivent être fournis et les champs optionnels absents reprennent leur valeur par défaut. `PATCH` ne modifie que les champs envoyés.

# Lancement

```bash
cd cours3-flask
python -m venv venv
source venv/bin/activate          # Windows : venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Interface web : <http://127.0.0.1:5000/salles> – API : <http://127.0.0.1:5000/api/salles> – Tests : `pytest -v`.

Sous Windows PowerShell, `curl` est un alias de `Invoke-WebRequest` : utiliser `curl.exe` ou `Invoke-RestMethod`.

# Exemples de requêtes et de réponses

Les réponses ci-dessous ont été obtenues en exécutant l'application avec les données de démonstration.

**Consulter une salle** : `GET /api/salles/1`

```
200 OK
{"id": 1, "code": "A101", "batiment": "Bâtiment A", "capacite": 40,
 "equipements": ["Projecteur", "Tableau blanc"], "statut": "disponible"}
```

**Filtrer** : `GET /api/salles?statut=disponible&capacite_min=50` renvoie 200 avec la seule salle B201 (120 places).

**Créer une salle** : `POST /api/salles` avec `{"code":"C301","batiment":"Bâtiment C","capacite":50}`

```
201 Created
{"id": 5, "code": "C301", "batiment": "Bâtiment C", "capacite": 50,
 "equipements": [], "statut": "disponible"}
```

**Donnée invalide** : même requête avec `"capacite": 0`

```
422 Unprocessable Entity
{"erreur": "Données invalides",
 "details": {"capacite": "Entier compris entre 1 et 500 attendu"}}
```

**Code en double** : création d'une salle de code `A101`

```
409 Conflict
{"erreur": "Le code A101 est déjà utilisé"}
```

**Modification partielle** : `PATCH /api/salles/3` avec `{"statut":"maintenance"}` renvoie 200 et la salle B201 avec le statut `maintenance`.

**Suppression d'une salle réservée** : `DELETE /api/salles/2`

```
409 Conflict
{"erreur": "Suppression impossible : la salle est réservée"}
```

Équivalent en ligne de commande :

```bash
curl http://127.0.0.1:5000/api/salles/1
curl -X POST http://127.0.0.1:5000/api/salles -H "Content-Type: application/json" \
     -d '{"code":"C301","batiment":"Bâtiment C","capacite":50}'
curl -X DELETE http://127.0.0.1:5000/api/salles/2
```

# Captures d'écran commentées

**Liste des salles** (`/salles`). Le template `liste.html` hérite de `base.html` (héritage Jinja). Les statuts sont affichés avec une couleur selon leur valeur.

![Liste des salles](docs/captures/01-liste-salles.png)

**Filtre par bâtiment** (`/salles?batiment=Bâtiment B`). Le paramètre de requête est lu par la vue et appliqué à la requête SQLAlchemy.

![Filtre par bâtiment](docs/captures/02-filtre-batiment.png)

**Détail d'une salle** (`/salles/2`). Si l'identifiant n'existe pas, la vue renvoie une erreur 404 (`get_or_404`).

![Détail d'une salle](docs/captures/03-detail-salle.png)

**Réponse JSON de l'API** (`/api/salles/1`). L'option `ensure_ascii=False` conserve les accents dans le JSON.

![Réponse JSON de l'API](docs/captures/04-api-salle-json.png)

# Tests

`pytest -v` exécute **13 tests** : tous passent. Chaque test utilise une base SQLite **en mémoire**, créée par la fabrique d'application.

| Test | Vérifie |
|---|---|
| `test_liste`, `test_filtres` | Liste complète et filtres par bâtiment, statut, capacité |
| `test_consulter`, `test_introuvable` | Consultation (200) et salle inconnue (404) |
| `test_creer` | Création (201) |
| `test_creer_invalide`, `test_creer_sans_json` | Données invalides et corps absent (422) |
| `test_code_en_double` | Unicité du code (409) |
| `test_patch`, `test_put_remplace` | Modification partielle et remplacement |
| `test_supprimer` | Suppression (204) |
| `test_supprimer_salle_reservee_409` | Règle métier : salle réservée non supprimable |
| `test_pages_web` | Pages HTML accessibles |

# Limites

- Pas d'authentification ni de gestion des droits : toute personne qui accède à l'API peut modifier les salles.
- Pas de gestion des réservations (hors du périmètre du TP) : le statut `reservee` est un simple champ.
- Pas de migrations de base de données (Flask-Migrate ou Alembic seraient ajoutés en production).
- Les équipements sont stockés dans une chaîne séparée par des virgules, ce qui est simple mais interdit les noms contenant une virgule (ils sont refusés à la validation). Une table séparée serait plus rigoureuse.
- Le serveur de développement de Flask ne doit pas être utilisé en production : on utiliserait Gunicorn ou Waitress derrière un serveur web.
- Pas de pagination des résultats de l'API.

# Conclusion

Flask permet de construire rapidement une application organisée à partir de peu de composants : Blueprints pour séparer web et API, application factory pour la testabilité, SQLAlchemy pour la persistance et Flask-RESTful pour exposer des ressources. Sa légèreté impose en contrepartie de faire soi-même des choix que d'autres frameworks (comme Django) font à notre place, par exemple la validation, la structure du projet et l'administration. Ici, isoler la validation dans `services.py` et adopter un format d'erreur unique rend l'API prévisible et testable.

# Références

- Cours 3 – Flask et les microframeworks web, Dr C. A. Telmoud, Université de Nouakchott, 2026-2027.
- Flask – Documentation officielle : <https://flask.palletsprojects.com/>
- Werkzeug : <https://werkzeug.palletsprojects.com/>
- Jinja : <https://jinja.palletsprojects.com/>
- Flask-RESTful : <https://flask-restful.readthedocs.io/>
- Flask-SQLAlchemy : <https://flask-sqlalchemy.palletsprojects.com/>
- Code du TP : dossier `cours3-flask/` de ce dépôt.
