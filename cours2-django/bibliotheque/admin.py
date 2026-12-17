from django.contrib import admin

from .models import Auteur, Categorie, Emprunt, Livre, Membre


@admin.register(Auteur)
class AuteurAdmin(admin.ModelAdmin):
    list_display = ("nom", "prenom")
    search_fields = ("nom", "prenom")


@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    search_fields = ("nom",)


@admin.register(Livre)
class LivreAdmin(admin.ModelAdmin):
    list_display = ("titre", "auteur", "categorie", "annee", "exemplaires", "exemplaires_disponibles")
    list_filter = ("categorie", "annee")
    search_fields = ("titre", "isbn", "auteur__nom")


@admin.register(Membre)
class MembreAdmin(admin.ModelAdmin):
    list_display = ("nom", "prenom", "email")
    search_fields = ("nom", "prenom", "email")


@admin.register(Emprunt)
class EmpruntAdmin(admin.ModelAdmin):
    list_display = ("livre", "membre", "date_emprunt", "date_retour")
    list_filter = ("date_retour",)
    date_hierarchy = "date_emprunt"
