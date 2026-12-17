---
title: "Compte rendu 1 – Analyse architecturale d'un système d'information universitaire"
subtitle: "Introduction aux frameworks Python – Cours 1"
author: "Khadijetou Ahmed – Matricule C21293"
date: "Décembre 2026"
lang: fr
---

**Master Systèmes d'Information – Département d'Informatique**
Faculté des Sciences et Techniques, Université de Nouakchott – Année universitaire 2026-2027
Enseignant : Dr Cheikh Ahmed Telmoud

# Résumé

Ce compte rendu présente l'analyse architecturale d'un système d'information universitaire de gestion et de consultation des notes. Après avoir identifié les acteurs et les fonctionnalités principales, il propose une architecture en couches organisée autour d'une API REST consommée par plusieurs clients (portail web, espace enseignants, application mobile, tableau de bord). Un parcours utilisateur, la consultation des notes par un étudiant, est détaillé étape par étape. Les principes d'inversion de contrôle (IoC) et DRY sont illustrés à partir du code de l'API FastAPI réalisée au TP 4, et les ressources REST du système sont décrites avec leurs méthodes HTTP et leurs codes de statut. Le rapport se termine par les avantages et les limites de l'architecture retenue.

**Mots-clés** : architecture logicielle, framework, IoC, DRY, REST, API, système d'information.

# Introduction

Le cours 1 présente un framework comme une structure qui organise la construction, l'exécution et l'évolution d'une application. Ce compte rendu applique ces notions à un cas concret : un système d'information universitaire qui gère des étudiants, des modules et des notes.

**Objectifs.** Il s'agit de (i) identifier les acteurs, les composants et leurs responsabilités ; (ii) représenter l'architecture et un flux de traitement par des schémas ; (iii) repérer les principes IoC et DRY dans un code réel ; (iv) identifier des ressources REST et les méthodes HTTP associées.

**Démarche.** L'analyse est conceptuelle. Elle s'appuie sur l'API de gestion des notes réalisée au TP 4 (FastAPI), dont les 13 tests automatisés passent, pour fournir des exemples vérifiables.

**Plan.** La suite suit les huit points demandés : présentation du système, acteurs et fonctionnalités, schéma d'architecture, parcours utilisateur, IoC et DRY, ressources REST, conclusion, références.

# 1. Présentation du système et de son domaine

Le système étudié est un **système d'information universitaire de gestion et de consultation des notes**. Il s'agit du cas d'étude proposé en cours (portail étudiants, espace enseignants, application mobile, service de consultation des notes, tableau de bord d'administration).

L'analyse est **conceptuelle** : elle décrit une architecture type de ce genre de système, sans prétendre décrire le fonctionnement interne d'un établissement réel. Pour ancrer l'analyse dans du concret, la partie « ressources REST » s'appuie sur l'API réalisée au TP 4 (`cours4-fastapi/` du dépôt), dont les routes ont été testées.

**Domaine** : enseignement supérieur, gestion de la scolarité. Le système répond aux besoins suivants :

- enregistrer les étudiants, les modules (matières) et leurs coefficients ;
- saisir et corriger les notes ;
- calculer les moyennes pondérées et les mentions ;
- permettre à chaque acteur de consulter les informations qui le concernent.

# 2. Acteurs et fonctionnalités principales

| Acteur | Fonctionnalités principales |
|---|---|
| **Étudiant** | Consulter ses notes, sa moyenne et sa mention, son profil. |
| **Enseignant** | Saisir et corriger les notes de ses modules, consulter les listes d'étudiants. |
| **Administration** | Gérer les étudiants et les modules, superviser via un tableau de bord. |
| **Application mobile** (acteur système) | Consulter les notes via la même API que le portail web. |

Les responsabilités métier se répartissent ainsi :

- **Données et règles métier** : étudiants, modules, notes ; calcul des moyennes ; contrôles de cohérence (note comprise entre 0 et 20, pas de doublon de note, pas de suppression d'un étudiant ayant des notes).
- **Présentation** : portail web, espace enseignants, application mobile, tableau de bord.
- **Échanges** : API exposant les ressources aux différents clients.

# 3. Schéma d'architecture simplifié

![Architecture en couches du système d'information universitaire](schemas/architecture.png)

**Lecture du schéma**

1. Quatre **clients** (portail web, espace enseignants, application mobile, tableau de bord) ne communiquent jamais directement avec la base de données.
2. Tous passent par une **API REST** unique (JSON sur HTTP). Elle assure le routage, la validation des entrées et l'authentification.
3. La **couche métier** regroupe les services (étudiants, notes, modules) et le calcul des moyennes et mentions.
4. La **base de données** persiste étudiants, modules et notes.

Cette séparation en couches suit le principe de **séparation des responsabilités** : on peut changer l'interface mobile ou la base de données sans réécrire la logique métier.

# 4. Un parcours utilisateur et son flux de traitement

**Parcours : un étudiant consulte ses notes depuis le portail web.**

![Flux de traitement – consultation des notes](schemas/flux-consultation-notes.png)

| Étape | Description |
|---|---|
| 1 | L'étudiant clique sur « Mes notes ». |
| 2 | Le navigateur envoie `GET /etudiants/1/notes` à l'API. |
| 3 | L'API vérifie l'identité et les paramètres (validation). Si l'étudiant n'existe pas, elle renvoie **404**. |
| 4 | Le service métier récupère les notes et les coefficients des modules. |
| 5 | La base de données renvoie les lignes correspondantes. |
| 6 | L'API renvoie **200 OK** avec une réponse JSON. |
| 7 | Le portail affiche le relevé à l'étudiant. |

Ce flux correspond au cycle requête-réponse HTTP vu en cours : le client émet une requête, le framework la route vers la bonne fonction, qui s'appuie sur la couche métier puis sur les données, et la réponse retourne au client.

# 5. Illustration des principes IoC et DRY

## 5.1 Inversion de contrôle (IoC)

Avec une bibliothèque, c'est **notre code qui appelle** la bibliothèque. Avec un framework, c'est **le framework qui appelle notre code** : il contrôle le flux d'exécution (réception de la requête, routage, appel de la bonne fonction, construction de la réponse).

Illustration dans l'API du TP 4 : la fonction `consulter` n'appelle jamais elle-même la vérification de l'étudiant. Elle déclare simplement qu'elle en a besoin :

```python
@router.get("/{etudiant_id}", response_model=EtudiantOut)
def consulter(etu: dict = Depends(etudiant_existant)):
    return etu
```

C'est FastAPI qui exécute `etudiant_existant` **avant** la fonction, en lui fournissant `etudiant_id` extrait de l'URL, et qui injecte le résultat. Ce mécanisme d'**injection de dépendances** est une forme d'IoC. Il a un second avantage : dans les tests, on peut remplacer le stockage par un stockage de test sans modifier le code des routes.

## 5.2 Principe DRY (Don't Repeat Yourself)

Une même connaissance ne doit exister qu'à un seul endroit. Exemples relevés dans le système :

| Règle ou connaissance | Où elle est centralisée |
|---|---|
| « L'étudiant doit exister, sinon 404 » | Dépendance `etudiant_existant`, réutilisée par toutes les routes `/etudiants/{id}…` |
| Paramètres de pagination (`skip`, `limit`) | Dépendance `pagination`, partagée par les routes de liste |
| Format et bornes des données (note de 0 à 20, email valide) | Modèles Pydantic (`schemas.py`) |
| Calcul de la moyenne pondérée et de la mention | Une seule route/fonction `moyenne` |

Sans DRY, la vérification d'existence serait recopiée dans chaque route : une modification de la règle exigerait de corriger tous les endroits, avec un risque d'oubli.

# 6. Ressources REST et méthodes HTTP

Une API est **RESTful** lorsqu'elle expose des **ressources** identifiées par des URL et manipulées par les méthodes HTTP standard. Pour ce système, les ressources principales sont les **étudiants**, les **modules** et les **notes**.

| Ressource | Méthode | URL | Effet | Statuts |
|------------|-----|----------------|----------------|--------|
| Collection d'étudiants | GET | `/etudiants` | Lister (filtre `filiere`, pagination) | 200, 422 |
| | POST | `/etudiants` | Créer | 201, 409, 422 |
| Un étudiant | GET | `/etudiants/{id}` | Consulter | 200, 404 |
| | PUT | `/etudiants/{id}` | Remplacer entièrement | 200, 404, 422 |
| | PATCH | `/etudiants/{id}` | Modifier partiellement | 200, 404, 422 |
| | DELETE | `/etudiants/{id}` | Supprimer | 204, 404, 409 |
| Notes d'un étudiant | GET | `/etudiants/{id}/notes` | Lister ses notes | 200, 404 |
| Moyenne d'un étudiant | GET | `/etudiants/{id}/moyenne` | Moyenne pondérée et mention | 200, 404 |
| Collection de notes | POST | `/notes` | Enregistrer une note | 201, 404, 409, 422 |
| Une note | PATCH | `/notes/{id}` | Corriger la valeur | 200, 404, 422 |

Exemple de réponse (testé) pour `GET /etudiants/1/moyenne` :

```json
{"etudiant_id": 1, "nombre_modules": 2, "moyenne": 14.0, "mention": "Bien"}
```

**Remarque.** Une API HTTP/JSON n'est pas automatiquement RESTful. Ici, les URL désignent des noms (ressources) et non des verbes, les méthodes HTTP portent l'action, et les codes de statut (201, 204, 404, 409, 422) décrivent précisément le résultat. Les règles de cohérence (409 en cas de doublon ou de suppression d'une donnée référencée) sont documentées.

# 7. Conclusion

**Architecture retenue** : architecture en couches avec une API REST centrale, consommée par plusieurs clients (web, mobile, administration), s'appuyant sur une couche métier et une base de données.

**Avantages observables**

- Un seul point d'accès aux données pour tous les clients : règles métier cohérentes.
- Les composants évoluent indépendamment (interface, logique, stockage).
- Validation et documentation automatiques avec FastAPI (Swagger sur `/docs`).
- Testabilité : l'injection de dépendances permet de substituer le stockage.

**Limites observables**

- L'API du TP 4 utilise un stockage **en mémoire** : les données disparaissent à l'arrêt, ce qui convient à un exercice mais pas à la production.
- L'authentification et la gestion des droits (qui peut modifier une note ?) ne sont pas implémentées : elles sont indispensables dans un vrai système.
- Une API centrale devient un point de défaillance unique et exige une exploitation soignée (disponibilité, sécurité, performances).
- Une architecture en couches peut sembler lourde pour un très petit système.

# 8. Références

- Cours 1 – Introduction aux frameworks Python et architectures logicielles, Dr C. A. Telmoud, Université de Nouakchott, 2026-2027.
- Fowler, M. – Architecture et conception logicielle : <https://martinfowler.com/>
- Microsoft – Inversion of Control et injection de dépendances : <https://learn.microsoft.com/>
- FastAPI – Dependencies : <https://fastapi.tiangolo.com/tutorial/dependencies/>
- MDN – Méthodes de requête HTTP : <https://developer.mozilla.org/fr/docs/Web/HTTP/Methods>
- Fielding, R. – *Architectural Styles and the Design of Network-based Software Architectures* (2000) : <https://www.ics.uci.edu/~fielding/pubs/dissertation/top.htm>
- REST API Tutorial : <https://restfulapi.net/>
- Code du TP 4 : dossier `cours4-fastapi/` de ce dépôt.
