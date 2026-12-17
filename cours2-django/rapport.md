---
title: "Compte rendu 2 – Conception d'une application web full-stack avec Django"
subtitle: "Introduction aux frameworks Python – Cours 2 : gestion d'une bibliothèque universitaire"
author: "Khadijetou Ahmed – Matricule C21293"
date: "Décembre 2026"
lang: fr
---

**Master Systèmes d'Information – Département d'Informatique**
Faculté des Sciences et Techniques, Université de Nouakchott – Année universitaire 2026-2027
Enseignant : Dr Cheikh Ahmed Telmoud

# Résumé

Ce compte rendu étudie la conception d'une application web full-stack avec Django à partir d'un cas de gestion : une bibliothèque universitaire. Il rappelle l'historique et la philosophie du framework, définit le besoin métier et les acteurs, puis décrit l'architecture MVT et le cycle d'une requête. Un modèle de données de cinq entités est présenté, ainsi que le rôle de l'ORM, des migrations et de l'interface d'administration. Deux middlewares personnalisés illustrent les traitements transversaux. Une mini-application, accompagnée de 18 tests automatisés, a été réalisée en suivant la démarche du tutoriel officiel ; ses fonctionnalités sont documentées par des captures d'écran commentées. Le rapport s'achève sur les difficultés rencontrées, les limites et une conclusion.

**Mots-clés** : Django, MVT, ORM, migrations, administration, middleware, application web.

# Introduction

Le cours 2 présente Django comme un framework web complet, issu de besoins éditoriaux concrets et fondé sur les principes DRY, de couplage faible et de cohérence. Ce compte rendu met ces notions en pratique sur une application de gestion de bibliothèque.

**Objectifs.** Il s'agit de (i) situer Django et sa philosophie ; (ii) modéliser un domaine de gestion avec au moins trois entités ; (iii) comprendre le rôle de l'ORM, des migrations, de l'Admin et des middlewares ; (iv) réaliser et tester une mini-application comprenant modèles, migrations, vues, templates et Admin.

**Démarche et environnement.** L'application suit les étapes du tutoriel officiel (projet, application, modèles, migrations, vues, templates, Admin), adaptées au domaine choisi. Elle a été testée avec Python 3.13 et Django 5.2, sur SQLite. Les données sont fictives.

**Plan.** La suite suit les points demandés : historique, besoin métier, MVT, modèle de données, ORM-migrations-Admin, middlewares, mini-application, captures commentées, difficultés, limites, conclusion, références.

# 1. Historique et philosophie de Django

**Définition.** Django est un framework web Python de haut niveau, open source, *full-stack* : il fournit dans un ensemble cohérent le routage, les vues, les templates, l'ORM, les formulaires, l'authentification, l'administration et les middlewares.

**Historique** (d'après le cours 2 et le site officiel) :

| Date | Étape |
|---|---|
| 2003 | Développement initial par l'équipe web du journal *Lawrence Journal-World* (Kansas), pour produire rapidement des sites d'information. |
| 2003–2005 | Extraction et généralisation des composants réutilisés. |
| Juillet 2005 | Publication en open source sous le nom Django. |
| Septembre 2008 | Django 1.0, étape de maturité. |
| Depuis | Évolution continue, gouvernance communautaire. |

Cette origine explique les choix de Django : délais courts, sites riches en contenu, évolutions fréquentes, réutilisation de code fiable.

**Philosophie** : développement rapide, **DRY**, couplage faible (*loose coupling*), moins de code répétitif, « explicite vaut mieux qu'implicite », cohérence des conventions. La formule *batteries included* résume l'idée : un projet dispose immédiatement d'une base fonctionnelle (ORM, Admin, authentification, sessions, sécurité, tests) sans assembler chaque brique séparément.

# 2. Besoin métier et acteurs

**Cas de gestion choisi : une bibliothèque universitaire.**

Besoin : gérer le catalogue des livres, les membres inscrits et les emprunts, en garantissant qu'on ne prête pas un livre dont tous les exemplaires sont sortis.

| Acteur | Besoins | Interface Django utilisée |
|---|---|---|
| **Lecteur / membre** | Rechercher un livre, voir sa disponibilité, emprunter | Vues et templates publics |
| **Bibliothécaire** | Suivre les emprunts, enregistrer les retours | Vues publiques (`/emprunts/`) |
| **Administrateur** | Gérer les référentiels (auteurs, catégories, livres, membres) | Django Admin |

**Règles métier** : un livre ne peut être emprunté que s'il reste un exemplaire disponible ; la date de retour ne peut pas précéder la date d'emprunt ; l'ISBN et l'email d'un membre sont uniques ; on ne supprime pas un auteur, une catégorie, un livre ou un membre encore référencé (`on_delete=PROTECT`).

Question de conception du cours : *quelles fonctions dans l'Admin, quelles dans des vues dédiées ?* Les référentiels (CRUD simple, réservé au personnel) vont dans l'Admin ; les parcours des lecteurs (recherche, emprunt) ont des vues dédiées.

# 3. Architecture MVT et cycle d'une requête

| Couche | Rôle | Dans le projet |
|---|---|---|
| **Model** | Structure des données, relations, règles du domaine, persistance via l'ORM | `bibliotheque/models.py` |
| **View** | Reçoit la requête, orchestre le traitement, prépare la réponse | `bibliotheque/views.py` |
| **Template** | Présentation HTML, héritage de gabarit | `bibliotheque/templates/` |

La *View* de Django joue un rôle proche du *Controller* de MVC ; la correspondance est fonctionnelle, pas nominale.

![Cycle d'une requête dans l'application](docs/schemas/mvt.png)

**Cycle commenté (page d'accueil `GET /`)**

1. Le navigateur envoie la requête HTTP.
2. Elle traverse les **middlewares** (sécurité, sessions, CSRF, authentification, puis nos deux middlewares).
3. Le **dispatcher d'URL** (`config/urls.py` puis `bibliotheque/urls.py`) choisit la vue `liste_livres`.
4. La vue interroge le modèle `Livre` via l'**ORM**, qui génère le SQL.
5. La vue transmet le résultat au **template** `liste.html` (qui hérite de `base.html`).
6. Le HTML devient une `HttpResponse` qui repasse par les middlewares **dans l'ordre inverse**, puis revient au client.

**Structure du projet** (un projet, une application) :

```
cours2-django/
├── manage.py
├── config/                  # projet : settings.py, urls.py
└── bibliotheque/            # application
    ├── models.py  views.py  urls.py  admin.py  middleware.py
    ├── migrations/0001_initial.py
    ├── templates/bibliotheque/{base,liste,detail,emprunts}.html
    ├── static/bibliotheque/style.css
    ├── management/commands/seed.py
    └── tests.py
```

# 4. Modèle de données

Cinq entités et quatre relations :

![Modèle de données (diagramme entité-association)](docs/schemas/er.png)

| Relation | Type Django | Signification |
|---|---|---|
| Auteur → Livre | `ForeignKey` (1-N) | Un auteur écrit plusieurs livres |
| Catégorie → Livre | `ForeignKey` (1-N) | Une catégorie regroupe plusieurs livres |
| Livre → Emprunt | `ForeignKey` (1-N) | Un livre est emprunté plusieurs fois |
| Membre → Emprunt | `ForeignKey` (1-N) | Un membre effectue plusieurs emprunts |

Extrait du modèle `Livre`, avec la règle de disponibilité écrite **une seule fois** (principe DRY) et réutilisée par les vues, les templates et l'Admin :

```python
class Livre(models.Model):
    titre = models.CharField(max_length=200)
    isbn = models.CharField("ISBN", max_length=13, unique=True)
    exemplaires = models.PositiveSmallIntegerField(default=1)
    auteur = models.ForeignKey(Auteur, on_delete=models.PROTECT, related_name="livres")
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, related_name="livres")

    @property
    def exemplaires_disponibles(self):
        en_cours = self.emprunts.filter(date_retour__isnull=True).count()
        return self.exemplaires - en_cours
```

# 5. ORM, migrations et Admin

## 5.1 ORM et QuerySets

L'ORM permet de manipuler la base en Python. La recherche de la page d'accueil (`?q=alg`) s'écrit :

```python
Livre.objects.select_related("auteur", "categorie").filter(titre__icontains="alg")
```

SQL réellement généré (relevé avec `CaptureQueriesContext`) :

```sql
SELECT ... FROM "bibliotheque_livre"
INNER JOIN "bibliotheque_auteur"    ON ("bibliotheque_livre"."auteur_id" = "bibliotheque_auteur"."id")
INNER JOIN "bibliotheque_categorie" ON ("bibliotheque_livre"."categorie_id" = "bibliotheque_categorie"."id")
WHERE "bibliotheque_livre"."titre" LIKE '%alg%' ESCAPE '\'
ORDER BY "bibliotheque_livre"."titre" ASC
```

Points illustrés du cours : le QuerySet est **évalué à la demande** ; `select_related` charge l'auteur et la catégorie **dans la même requête** (jointure) et évite une requête supplémentaire par livre (problème « N+1 »).

## 5.2 Migrations

```bash
python manage.py makemigrations bibliotheque   # génère migrations/0001_initial.py
python manage.py sqlmigrate bibliotheque 0001  # affiche le SQL
python manage.py migrate                       # applique à la base
```

Sortie de `makemigrations` :

```
Migrations for 'bibliotheque':
  bibliotheque/migrations/0001_initial.py
    + Create model Auteur
    + Create model Categorie
    + Create model Membre
    + Create model Livre
    + Create model Emprunt
```

Extrait du SQL produit par `sqlmigrate` (SQLite) :

```sql
CREATE TABLE "bibliotheque_livre" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT,
  "titre" varchar(200) NOT NULL, "isbn" varchar(13) NOT NULL UNIQUE, ...,
  "auteur_id" bigint NOT NULL REFERENCES "bibliotheque_auteur" ("id") ...);
```

La migration est **versionnée avec le code** : un autre poste exécute `migrate` pour obtenir le même schéma. Une migration peut affecter des données existantes ; en production elle doit être relue et testée.

## 5.3 Interface d'administration

Chaque modèle est enregistré dans `bibliotheque/admin.py` avec `@admin.register`. La classe `LivreAdmin` personnalise la liste (colonnes dont la disponibilité calculée, filtres par catégorie et année, recherche par titre, ISBN et auteur). L'Admin est un outil de **back-office** : il ne remplace pas l'interface destinée aux lecteurs.

# 6. Deux middlewares (traitements transversaux)

Un middleware enveloppe la vue : le code avant `get_response` s'exécute à l'aller, le code après au retour. Nous en avons écrit deux (`bibliotheque/middleware.py`), déclarés dans `MIDDLEWARE` à la fin de la liste.

| Middleware | Rôle | Effet observable |
|---|---|---|
| `ChronometreMiddleware` | Mesure le temps de traitement | En-tête de réponse `X-Temps-Reponse-ms` |
| `JournalRequetesMiddleware` | Journalise méthode, chemin et statut | Ligne `GET / -> 200` dans la console |

```python
class ChronometreMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        debut = time.perf_counter()
        reponse = self.get_response(request)          # appelle la suite de la chaîne
        reponse["X-Temps-Reponse-ms"] = f"{(time.perf_counter() - debut) * 1000:.1f}"
        return reponse
```

Vérification en ligne de commande : `curl -I http://127.0.0.1:8000/` affiche l'en-tête `X-Temps-Reponse-ms`. Ces traitements sont **transversaux** : on ne les recopie pas dans chaque vue.

Le projet bénéficie aussi des middlewares intégrés : `SecurityMiddleware`, `SessionMiddleware`, `CsrfViewMiddleware` (protection CSRF des formulaires POST, d'où `{% csrf_token %}` dans les templates), `AuthenticationMiddleware`, `MessageMiddleware`. L'**ordre** compte : exécution dans l'ordre de la liste à l'entrée, en sens inverse au retour.

# 7. Mini-application réalisée

L'application suit la démarche du tutoriel officiel (projet, application, modèles, migrations, vues, templates, Admin) sur un domaine de gestion.

## 7.1 Installation et lancement

```bash
cd cours2-django
python -m venv venv
source venv/bin/activate            # Windows : venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed               # données fictives
python manage.py createsuperuser    # pour l'Admin
python manage.py runserver
```

Application : <http://127.0.0.1:8000/> – Admin : <http://127.0.0.1:8000/admin/> – Tests : `python manage.py test`.

## 7.2 Routes

| URL | Vue | Description |
|---|---|---|
| `/` | `liste_livres` | Catalogue, recherche `?q=`, filtre `?categorie=` |
| `/livres/<id>/` | `detail_livre` | Fiche, disponibilité, formulaire d'emprunt, historique |
| `/livres/<id>/emprunter/` | `emprunter` | POST uniquement : crée un emprunt |
| `/emprunts/` | `liste_emprunts` | Liste des emprunts |
| `/emprunts/<id>/rendre/` | `rendre` | POST uniquement : enregistre le retour |
| `/admin/` | Django Admin | Gestion des référentiels |

## 7.3 Tests

`python manage.py test` exécute **18 tests** (modèles, règles métier, vues, middlewares, Admin) : tous passent. Ils vérifient notamment :

- le refus d'un emprunt quand il ne reste aucun exemplaire ;
- la libération d'un exemplaire au retour ;
- le refus de `date_retour` antérieure à `date_emprunt` ;
- le **405** sur un GET vers une route réservée au POST ;
- le **404** sur un livre inconnu ;
- la présence de l'en-tête `X-Temps-Reponse-ms` et de la ligne de journal `GET / -> 200` ;
- la redirection vers la connexion pour un visiteur non authentifié sur l'Admin.

# 8. Captures commentées

Toutes les captures proviennent de l'application en fonctionnement (données fictives).

**Catalogue des livres** (`/`). Le template `liste.html` affiche les livres avec leur disponibilité calculée par la propriété `exemplaires_disponibles`. Le formulaire GET alimente `request.GET` dans la vue.

![Catalogue](docs/captures/01-catalogue.png)

**Recherche** (`/?q=alg`). Le QuerySet est filtré avec `icontains` sur le titre et sur le nom de l'auteur (insensible à la casse).

![Recherche](docs/captures/02-recherche.png)

**Emprunt réussi.** Après un POST, la vue crée l'`Emprunt`, ajoute un message (framework `messages`, affiché par le template de base) et redirige (motif POST-redirect-GET). Le nombre d'exemplaires disponibles passe de 2 à 1.

![Emprunt réussi](docs/captures/03-emprunt-reussi.png)

**Livre indisponible.** Le seul exemplaire est sorti : le formulaire d'emprunt disparaît. La règle est aussi appliquée côté modèle (`Emprunt.clean`), donc une requête POST forgée à la main est refusée également.

![Livre indisponible](docs/captures/04-livre-indisponible.png)

**Liste des emprunts.** Le bouton « Marquer rendu » n'apparaît que pour les emprunts en cours.

![Emprunts](docs/captures/05-emprunts.png)

**Administration – connexion.** Page fournie par Django (`django.contrib.admin`), sans code de notre part.

![Connexion à l'Admin](docs/captures/06-admin-connexion.png)

**Administration – accueil.** Les cinq modèles apparaissent sous « Bibliothèque », avec les groupes et utilisateurs du module d'authentification.

![Accueil de l'Admin](docs/captures/07-admin-accueil.png)

**Administration – liste des livres.** Colonnes personnalisées (dont « Exemplaires disponibles »), filtres latéraux par catégorie et année, champ de recherche.

![Liste des livres dans l'Admin](docs/captures/08-admin-livres.png)

**Administration – formulaire d'un livre.** Formulaire généré automatiquement à partir du modèle : les clés étrangères deviennent des listes déroulantes et les contraintes (longueur, unicité) sont validées.

![Formulaire de livre dans l'Admin](docs/captures/09-admin-livre-formulaire.png)

# 9. Difficultés rencontrées et solutions

| Difficulté | Solution retenue |
|---|---|
| `Model.save()` n'appelle pas les validations : un emprunt invalide pouvait être créé hors formulaire. | Appel de `full_clean()` dans `Emprunt.save()` ; la règle de disponibilité est dans `clean()`. |
| Où stocker le nombre d'exemplaires disponibles ? Un champ stocké risque de devenir incohérent avec les emprunts. | Valeur **calculée** (`exemplaires - emprunts non rendus`) : une seule source de vérité. |
| Requêtes SQL multipliées dans la liste (une par livre pour l'auteur et la catégorie). | `select_related("auteur", "categorie")`. |
| Une URL de modification d'état (emprunter, rendre) ne doit pas être déclenchée par un simple lien. | Décorateur `@require_POST` (réponse 405 sinon) et jeton CSRF dans les formulaires. |
| Suppression accidentelle d'un auteur ou d'un livre référencé. | `on_delete=PROTECT`. |

# 10. Limites

- Pas d'authentification pour les lecteurs : tout visiteur peut emprunter au nom d'un membre. Un système réel lierait les membres aux comptes utilisateurs.
- Pas de gestion des retards ni des pénalités.
- Base SQLite et `DEBUG = True` : adaptés au développement uniquement. En production : PostgreSQL ou équivalent, `DEBUG = False`, `ALLOWED_HOSTS`, clé secrète via la variable d'environnement `DJANGO_SECRET_KEY`, serveur WSGI/ASGI.
- Interface volontairement simple.

# 11. Conclusion

Django permet de passer rapidement d'un besoin de gestion à une application fonctionnelle : l'ORM et les migrations traduisent le modèle en base de données, l'Admin offre immédiatement un back-office, MVT sépare clairement données, traitement et présentation, et les middlewares prennent en charge les besoins transversaux. En contrepartie, il faut maîtriser les conventions du framework et l'ORM pour éviter les problèmes de performance, et prévoir seul le déploiement et la sécurité de l'exploitation. Django est un bon choix pour une application web structurée, riche en données, avec des fonctions métier et d'administration, ce qui est le cas de cette bibliothèque.

# 12. Références

- Cours 2 – Django : le développement web full-stack, Dr C. A. Telmoud, Université de Nouakchott, 2026-2027.
- Documentation officielle : <https://docs.djangoproject.com/>
- Tutoriel officiel : <https://docs.djangoproject.com/en/stable/intro/tutorial01/>
- Philosophie de conception : <https://docs.djangoproject.com/en/stable/misc/design-philosophies/>
- Présentation et sites utilisateurs : <https://www.djangoproject.com/start/overview/>
- Middleware : <https://docs.djangoproject.com/en/stable/topics/http/middleware/>
- Code du TP : dossier `cours2-django/` de ce dépôt.
