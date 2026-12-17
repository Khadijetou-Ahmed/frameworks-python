"""Charge des données fictives : ``python manage.py seed``."""
from datetime import date

from django.core.management.base import BaseCommand

from bibliotheque.models import Auteur, Categorie, Emprunt, Livre, Membre


class Command(BaseCommand):
    help = "Insère des données fictives (idempotent)."

    def handle(self, *args, **options):
        info, _ = Categorie.objects.get_or_create(nom="Informatique")
        math, _ = Categorie.objects.get_or_create(nom="Mathématiques")
        rom, _ = Categorie.objects.get_or_create(nom="Littérature")

        a1, _ = Auteur.objects.get_or_create(nom="Dupont", prenom="Alice")
        a2, _ = Auteur.objects.get_or_create(nom="Ndiaye", prenom="Moussa")
        a3, _ = Auteur.objects.get_or_create(nom="Salem", prenom="Fatima")

        livres = [
            ("Introduction aux bases de données", "9780000000011", 2019, 2, a1, info),
            ("Algorithmique et structures de données", "9780000000028", 2021, 1, a2, info),
            ("Algèbre linéaire appliquée", "9780000000035", 2018, 3, a3, math),
            ("Probabilités pour l'ingénieur", "9780000000042", 2020, 1, a3, math),
            ("Nouvelles du désert", "9780000000059", 2015, 2, a2, rom),
        ]
        for titre, isbn, annee, ex, auteur, cat in livres:
            Livre.objects.get_or_create(
                isbn=isbn,
                defaults=dict(titre=titre, annee=annee, exemplaires=ex, auteur=auteur, categorie=cat),
            )

        m1, _ = Membre.objects.get_or_create(email="aicha.mint@example.org", defaults=dict(nom="Mint", prenom="Aïcha"))
        Membre.objects.get_or_create(email="ahmed.ould@example.org", defaults=dict(nom="Ould", prenom="Ahmed"))

        algo = Livre.objects.get(isbn="9780000000028")
        if not Emprunt.objects.filter(livre=algo).exists():
            Emprunt.objects.create(livre=algo, membre=m1, date_emprunt=date(2026, 12, 1))

        self.stdout.write(self.style.SUCCESS("Données fictives chargées."))
