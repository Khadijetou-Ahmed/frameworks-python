from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Auteur, Categorie, Emprunt, Livre, Membre


class BaseTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.auteur = Auteur.objects.create(nom="Dupont", prenom="Alice")
        cls.cat = Categorie.objects.create(nom="Informatique")
        cls.autre_cat = Categorie.objects.create(nom="Mathématiques")
        cls.livre = Livre.objects.create(
            titre="Bases de données", isbn="9780000000011", annee=2019,
            exemplaires=1, auteur=cls.auteur, categorie=cls.cat,
        )
        cls.livre2 = Livre.objects.create(
            titre="Algèbre", isbn="9780000000028", annee=2018,
            exemplaires=2, auteur=cls.auteur, categorie=cls.autre_cat,
        )
        cls.membre = Membre.objects.create(nom="Mint", prenom="Aïcha", email="a@example.org")


class ModeleTests(BaseTest):
    def test_str(self):
        self.assertEqual(str(self.auteur), "Alice Dupont")
        self.assertEqual(str(self.livre), "Bases de données")

    def test_disponibilite_initiale(self):
        self.assertEqual(self.livre.exemplaires_disponibles, 1)
        self.assertTrue(self.livre.est_disponible)

    def test_emprunt_reduit_la_disponibilite(self):
        Emprunt.objects.create(livre=self.livre, membre=self.membre)
        self.assertEqual(self.livre.exemplaires_disponibles, 0)
        self.assertFalse(self.livre.est_disponible)

    def test_emprunt_impossible_sans_exemplaire(self):
        Emprunt.objects.create(livre=self.livre, membre=self.membre)
        with self.assertRaises(ValidationError):
            Emprunt.objects.create(livre=self.livre, membre=self.membre)

    def test_retour_libere_un_exemplaire(self):
        e = Emprunt.objects.create(livre=self.livre, membre=self.membre, date_emprunt=date(2026, 12, 1))
        e.date_retour = date(2026, 12, 10)
        e.save()
        self.assertEqual(self.livre.exemplaires_disponibles, 1)

    def test_date_retour_avant_emprunt_refusee(self):
        with self.assertRaises(ValidationError):
            Emprunt.objects.create(
                livre=self.livre, membre=self.membre,
                date_emprunt=date(2026, 12, 10), date_retour=date(2026, 12, 1),
            )

    def test_isbn_unique(self):
        from django.db import IntegrityError, transaction
        with self.assertRaises(IntegrityError), transaction.atomic():
            Livre.objects.create(titre="Doublon", isbn="9780000000011", annee=2020,
                                 auteur=self.auteur, categorie=self.cat)


class VueTests(BaseTest):
    def test_liste(self):
        r = self.client.get(reverse("liste_livres"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Bases de données")

    def test_recherche_et_filtre(self):
        r = self.client.get(reverse("liste_livres"), {"q": "algèbre"})
        self.assertContains(r, "Algèbre")
        self.assertNotContains(r, "Bases de données")
        r = self.client.get(reverse("liste_livres"), {"categorie": self.cat.pk})
        self.assertContains(r, "Bases de données")
        self.assertNotContains(r, "Algèbre")

    def test_detail_et_404(self):
        self.assertEqual(self.client.get(reverse("detail_livre", args=[self.livre.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("detail_livre", args=[9999])).status_code, 404)

    def test_emprunter_puis_refus(self):
        url = reverse("emprunter", args=[self.livre.pk])
        r = self.client.post(url, {"membre": self.membre.pk}, follow=True)
        self.assertContains(r, "emprunté par")
        r = self.client.post(url, {"membre": self.membre.pk}, follow=True)
        self.assertContains(r, "Aucun exemplaire disponible")
        self.assertEqual(Emprunt.objects.count(), 1)

    def test_emprunter_refuse_get(self):
        r = self.client.get(reverse("emprunter", args=[self.livre.pk]))
        self.assertEqual(r.status_code, 405)

    def test_rendre(self):
        e = Emprunt.objects.create(livre=self.livre, membre=self.membre)
        r = self.client.post(reverse("rendre", args=[e.pk]), follow=True)
        self.assertContains(r, "a été rendu")
        e.refresh_from_db()
        self.assertIsNotNone(e.date_retour)

    def test_liste_emprunts(self):
        Emprunt.objects.create(livre=self.livre, membre=self.membre)
        self.assertContains(self.client.get(reverse("liste_emprunts")), "Marquer rendu")


class MiddlewareTests(BaseTest):
    def test_en_tete_chronometre(self):
        r = self.client.get(reverse("liste_livres"))
        self.assertIn("X-Temps-Reponse-ms", r.headers)
        self.assertGreaterEqual(float(r.headers["X-Temps-Reponse-ms"]), 0)

    def test_journal_requetes(self):
        with self.assertLogs("bibliotheque.requetes", level="INFO") as cm:
            self.client.get(reverse("liste_livres"))
        self.assertIn("GET / -> 200", cm.output[0])


class AdminTests(BaseTest):
    def test_admin_requiert_connexion(self):
        r = self.client.get("/admin/bibliotheque/livre/")
        self.assertEqual(r.status_code, 302)

    def test_admin_superuser(self):
        from django.contrib.auth import get_user_model
        get_user_model().objects.create_superuser("root", "r@example.org", "pw")
        self.client.login(username="root", password="pw")
        r = self.client.get("/admin/bibliotheque/livre/")
        self.assertContains(r, "Bases de données")
