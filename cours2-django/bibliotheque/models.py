"""Modèle de données : gestion d'une bibliothèque universitaire.

Entités et relations :
    Auteur 1 ──< Livre >── 1 Categorie
    Membre 1 ──< Emprunt >── 1 Livre
"""
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Auteur(models.Model):
    nom = models.CharField(max_length=100)
    prenom = models.CharField("prénom", max_length=100)

    class Meta:
        ordering = ["nom", "prenom"]
        verbose_name = "auteur"

    def __str__(self):
        return f"{self.prenom} {self.nom}"


class Categorie(models.Model):
    nom = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ["nom"]
        verbose_name = "catégorie"

    def __str__(self):
        return self.nom


class Livre(models.Model):
    titre = models.CharField(max_length=200)
    isbn = models.CharField("ISBN", max_length=13, unique=True)
    annee = models.PositiveSmallIntegerField("année de publication")
    exemplaires = models.PositiveSmallIntegerField("nombre d'exemplaires", default=1)
    auteur = models.ForeignKey(Auteur, on_delete=models.PROTECT, related_name="livres")
    categorie = models.ForeignKey(
        Categorie, on_delete=models.PROTECT, related_name="livres", verbose_name="catégorie"
    )

    class Meta:
        ordering = ["titre"]

    def __str__(self):
        return self.titre

    @property
    def exemplaires_disponibles(self):
        """Exemplaires - emprunts non rendus (règle métier centralisée, DRY)."""
        en_cours = self.emprunts.filter(date_retour__isnull=True).count()
        return self.exemplaires - en_cours

    @property
    def est_disponible(self):
        return self.exemplaires_disponibles > 0


class Membre(models.Model):
    nom = models.CharField(max_length=100)
    prenom = models.CharField("prénom", max_length=100)
    email = models.EmailField(unique=True)

    class Meta:
        ordering = ["nom", "prenom"]

    def __str__(self):
        return f"{self.prenom} {self.nom}"


class Emprunt(models.Model):
    livre = models.ForeignKey(Livre, on_delete=models.PROTECT, related_name="emprunts")
    membre = models.ForeignKey(Membre, on_delete=models.PROTECT, related_name="emprunts")
    date_emprunt = models.DateField(default=timezone.localdate)
    date_retour = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-date_emprunt", "-id"]

    def __str__(self):
        return f"{self.livre} → {self.membre}"

    def clean(self):
        # Règle métier : on ne peut emprunter qu'un livre disponible.
        if self.pk is None and self.livre_id and not self.livre.est_disponible:
            raise ValidationError("Aucun exemplaire disponible pour ce livre.")
        if self.date_retour and self.date_retour < self.date_emprunt:
            raise ValidationError("La date de retour précède la date d'emprunt.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def en_cours(self):
        return self.date_retour is None
