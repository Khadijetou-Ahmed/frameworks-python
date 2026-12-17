---
title: "Compte rendu 4 – API de gestion des notes avec FastAPI"
subtitle: "Introduction aux frameworks Python – Cours 4 : FastAPI et les API modernes"
author: "Khadijetou Ahmed – Matricule C21293"
date: "Décembre 2026"
lang: fr
---

**Master Systèmes d'Information – Département d'Informatique**
Faculté des Sciences et Techniques, Université de Nouakchott – Année universitaire 2026-2027
Enseignant : Dr Cheikh Ahmed Telmoud

# Résumé

Ce compte rendu présente une API de gestion des notes académiques développée avec FastAPI. Elle expose trois ressources (étudiants, modules, notes) avec 17 routes, des schémas de validation Pydantic pour les données entrantes et sortantes, des contrôles de cohérence (note comprise entre 0 et 20, identifiants valides, absence de doublons) et le calcul d'une moyenne pondérée avec mention. La documentation interactive (Swagger UI) est générée automatiquement à partir du code. L'API est testée par 13 scénarios automatisés. Le rapport décrit l'architecture, les routes, les schémas, les scénarios de test avec captures de Swagger, et les limites de la solution.

**Mots-clés** : FastAPI, Pydantic, OpenAPI, Swagger UI, injection de dépendances, validation, API REST.

# Introduction

Le cours 4 présente FastAPI comme un framework Python spécialisé dans la création d'API, fondé sur le typage Python, Pydantic pour la validation, l'injection de dépendances et la génération automatique de la documentation OpenAPI.

**Objectif.** Développer une API de gestion des notes ou des résultats académiques, avec ses routes, ses schémas de validation et des captures de la documentation interactive.

**Travail réalisé** (selon les consignes) : définition des ressources ; choix des routes et des méthodes HTTP ; schémas de validation des entrées et des sorties ; contrôles de cohérence ; lancement de l'application et capture de `/docs` ; scénarios de test.

**Environnement.** Python 3.13, FastAPI 0.168, Pydantic 2.14, Uvicorn 0.57, pytest, httpx. Toutes les données sont fictives et stockées en mémoire.

**Plan.** Ressources et architecture, routes, schémas de validation, contrôles de cohérence, documentation interactive, scénarios de test, comparaison avec Flask-RESTful, limites, conclusion, références.

# Ressources et architecture

**Ressources principales** : les **étudiants**, les **modules** (matières avec un coefficient) et les **notes** (valeur obtenue par un étudiant dans un module, pour une session).

```
app/
├── main.py          # application FastAPI + inclusion des routeurs
├── schemas.py       # modèles Pydantic (validation entrées/sorties)
├── store.py         # stockage en mémoire + données fictives
├── dependencies.py  # injection de dépendances (pagination, étudiant existant)
└── routers/         # APIRouter : etudiants, modules, notes
tests/test_api.py    # 13 scénarios de test (pytest)
```

| Élément | Rôle |
|---|---|
| `main.py` | Crée l'application (titre, description, version affichés dans Swagger) et inclut les trois routeurs. |
| `routers/` | Un `APIRouter` par ressource, avec son préfixe et son étiquette (`tags`) pour regrouper les routes dans la documentation. |
| `schemas.py` | Modèles Pydantic qui décrivent et valident les données. |
| `dependencies.py` | Fonctions réutilisables injectées avec `Depends` : `pagination` et `etudiant_existant`. |
| `store.py` | Dictionnaires en mémoire et jeu de données fictives ; fonction `get_db()` injectée dans les routes. |

**Choix : routes en `def` et non en `async def`.** Le stockage en mémoire est synchrone et il n'y a pas de pilote de base de données asynchrone. FastAPI exécute alors ces routes dans un pool de threads, sans bloquer la boucle d'événements. `async def` serait utile avec un pilote asynchrone ou des appels réseau.

# Routes et méthodes HTTP

| Méthode | Route | Description | Succès | Erreurs |
|----|------------------|------------------------|----|---------------|
| GET | `/etudiants` | Lister (filtre `filiere`, pagination) | 200 | 422 |
| POST | `/etudiants` | Créer un étudiant | 201 | 409, 422 |
| GET | `/etudiants/{id}` | Consulter | 200 | 404 |
| PUT | `/etudiants/{id}` | Remplacer | 200 | 404, 422 |
| PATCH | `/etudiants/{id}` | Modifier partiellement | 200 | 404, 422 |
| DELETE | `/etudiants/{id}` | Supprimer | 204 | 404, 409 |
| GET | `/etudiants/{id}/notes` | Notes d'un étudiant | 200 | 404 |
| GET | `/etudiants/{id}/moyenne` | Moyenne pondérée et mention | 200 | 404 |
| GET | `/modules` | Lister les modules | 200 | |
| POST | `/modules` | Créer un module | 201 | 409, 422 |
| GET | `/modules/{code}` | Consulter | 200 | 404 |
| DELETE | `/modules/{code}` | Supprimer | 204 | 404, 409 |
| GET | `/notes` | Lister (filtre `module_code`) | 200 | |
| POST | `/notes` | Enregistrer une note | 201 | 404, 409, 422 |
| GET | `/notes/{id}` | Consulter | 200 | 404 |
| PATCH | `/notes/{id}` | Corriger la valeur | 200 | 404, 422 |
| DELETE | `/notes/{id}` | Supprimer | 204 | 404 |

Les noms de routes désignent des ressources (noms au pluriel), et la méthode HTTP exprime l'action. Les sous-ressources `/etudiants/{id}/notes` et `/etudiants/{id}/moyenne` expriment la relation entre un étudiant et ses notes.

**Calcul de la moyenne et mention.** Moyenne pondérée : somme (note × coefficient du module) divisée par la somme des coefficients. Mention : Très bien (≥ 16), Bien (≥ 14), Assez bien (≥ 12), Passable (≥ 10), Ajourné (en dessous de 10).

# Schémas de validation (Pydantic)

| Schéma | Champs et contraintes |
|---|---|
| `EtudiantCreate` | `nom` et `prenom` : 2 à 50 caractères ; `email` : format valide (expression régulière) ; `filiere` : 2 à 50 caractères. |
| `EtudiantUpdate` | Mêmes champs, tous optionnels (pour PATCH). |
| `EtudiantOut` | Champs de l'étudiant + `id` (réponse). |
| `ModuleCreate` | `code` au format `ABC123` (3 lettres majuscules + 3 chiffres) ; `intitule` : 3 à 100 caractères ; `coefficient` : supérieur à 0 et au plus 10. |
| `NoteCreate` | `etudiant_id` > 0 ; `module_code` au format `ABC123` ; `valeur` entre 0 et 20 ; `session` : `normale` (défaut) ou `rattrapage`. |
| `NoteUpdate` | `valeur` entre 0 et 20. |
| `MoyenneOut` | `etudiant_id`, `nombre_modules`, `moyenne`, `mention`. |

Extrait du schéma d'une note :

```python
class NoteBase(BaseModel):
    etudiant_id: int = Field(gt=0, examples=[1])
    module_code: str = Field(pattern=r"^[A-Z]{3}\d{3}$", examples=["FWK101"])
    valeur: float = Field(ge=0, le=20, description="Note comprise entre 0 et 20")
    session: Literal["normale", "rattrapage"] = "normale"
```

Les routes déclarent `response_model` : FastAPI filtre et valide aussi les **réponses**, et décrit le contrat dans la documentation OpenAPI.

# Contrôles de cohérence

| Contrôle | Réaction |
|---|---|
| Donnée hors contrainte (note 20,5 ou −1, email invalide, code de module `abc`) | 422, produit automatiquement par Pydantic |
| Étudiant ou module inexistant | 404 |
| Note en double (même étudiant, module et session) | 409 |
| Email d'étudiant ou code de module déjà utilisé | 409 |
| Suppression d'un étudiant ayant des notes, ou d'un module référencé par des notes | 409 |

**Injection de dépendances.** La dépendance `etudiant_existant` vérifie l'existence de l'étudiant et lève une erreur 404 sinon. Elle est réutilisée par toutes les routes `/etudiants/{id}…`, au lieu de répéter la vérification (principe DRY). La dépendance `get_db` fournit le stockage ; les tests la remplacent (`app.dependency_overrides`) par un stockage de test indépendant.

# Lancement

```bash
cd cours4-fastapi
python -m venv venv
source venv/bin/activate          # Windows : venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Swagger UI : <http://127.0.0.1:8000/docs> – ReDoc : <http://127.0.0.1:8000/redoc> – Schéma OpenAPI : <http://127.0.0.1:8000/openapi.json> – Tests : `pytest -v`.

# Documentation interactive : captures commentées

FastAPI génère la documentation OpenAPI à partir des routes, des schémas et des annotations de type ; aucun fichier de documentation n'est écrit à la main.

**Vue générale de Swagger UI** (`/docs`). Les routes sont regroupées par étiquettes (Étudiants, Modules, Notes, Accueil). La couleur indique la méthode HTTP. Le titre, la description et la version viennent de `main.py`. La section *Schemas* en bas liste les modèles Pydantic.

![Vue générale de Swagger UI](docs/captures/01-swagger-vue-generale.png){height=13cm}

**Scénario réussi : moyenne d'un étudiant.** Exécution de `GET /etudiants/1/moyenne`. La réponse est 200 avec une moyenne de 14 et la mention « Bien » (calcul : (15 × 3 + 12,5 × 2) / 5 = 14). Swagger affiche aussi la commande `curl` équivalente.

![Scénario : moyenne d'un étudiant](docs/captures/02-scenario-moyenne-200.png){height=11cm}

**Scénario d'erreur : note hors bornes.** Exécution de `POST /notes` avec une valeur de 20,5. La réponse est 422 : Pydantic indique le champ en cause (`valeur`), le type d'erreur (`less_than_equal`) et la limite (20). Le code de la route n'est pas exécuté, car la validation a lieu avant.

![Scénario : note hors bornes](docs/captures/03-scenario-note-422.png){height=11cm}

# Scénarios de test

`pytest -v` exécute **13 scénarios** : tous passent. Chaque test utilise un stockage neuf, injecté à la place du stockage réel.

| Scénario | Résultat attendu |
|---|---|
| Lister les étudiants | 200 |
| Créer un étudiant valide | 201 |
| Email invalide | 422 |
| Étudiant 999 inexistant | 404 |
| Note = 20,5 ou −1 | 422 |
| Note valide | 201 |
| Note en double (même étudiant, module, session) | 409 |
| Module inconnu | 404 |
| Moyenne de l'étudiant 1 : (15×3 + 12,5×2) / 5 | 14,0 |
| Supprimer un étudiant ayant des notes | 409 |
| Supprimer un étudiant sans notes | 204 |
| Code de module `abc` | 422 |
| Schéma OpenAPI disponible | 200 |

# Comparaison avec Flask-RESTful (TP 3)

| Aspect | Flask-RESTful (TP 3) | FastAPI (TP 4) |
|---|---|---|
| Validation | Écrite à la main dans `services.py` (`reqparse` déprécié) | Déclarative avec les types et Pydantic |
| Documentation | À rédiger séparément | Générée automatiquement (OpenAPI, Swagger UI) |
| Erreur de validation | Format d'erreur défini par nos soins | 422 standard avec détail du champ |
| Réutilisation | Fonctions utilitaires | Injection de dépendances (`Depends`) |
| Modèle d'exécution | WSGI | ASGI |
| Base de données | SQLAlchemy + SQLite | Stockage en mémoire (suffisant pour le TP) |

Flask laisse plus de liberté mais demande de construire soi-même la validation et la documentation ; FastAPI les fournit à partir des annotations de type.

# Limites

- **Stockage en mémoire** : les données disparaissent à l'arrêt du serveur et ne sont pas partagées entre plusieurs processus. Une vraie base (avec SQLAlchemy ou un pilote asynchrone) serait nécessaire en production.
- **Pas d'authentification ni d'autorisation** : n'importe quel client peut lire ou modifier les notes. Un système réel distinguerait étudiants, enseignants et administration (OAuth2 ou jetons JWT, que FastAPI sait gérer).
- **Pas de journalisation ni de traçabilité** des modifications de notes.
- **Pas de gestion de la concurrence** (deux modifications simultanées).
- La pagination est simple (`skip`, `limit`) et sans total de résultats.

# Conclusion

FastAPI permet de décrire le contrat d'une API directement dans le code : les annotations de type et les schémas Pydantic valident les données, filtrent les réponses et alimentent la documentation interactive. L'injection de dépendances évite de répéter les contrôles communs et facilite les tests. L'API réalisée respecte les règles demandées (note comprise entre 0 et 20, champs obligatoires, identifiants valides) et ses 13 scénarios de test passent. Pour une utilisation réelle, il faudrait y ajouter une base de données persistante et l'authentification.

# Références

- Cours 4 – FastAPI et les API modernes, Dr C. A. Telmoud, Université de Nouakchott, 2026-2027.
- FastAPI – Documentation : <https://fastapi.tiangolo.com/>
- FastAPI – Tutoriel : <https://fastapi.tiangolo.com/tutorial/>
- FastAPI – Dépendances : <https://fastapi.tiangolo.com/tutorial/dependencies/>
- FastAPI – Async : <https://fastapi.tiangolo.com/async/>
- Starlette : <https://www.starlette.io/>
- Pydantic : <https://docs.pydantic.dev/>
- Code du TP : dossier `cours4-fastapi/` de ce dépôt.
