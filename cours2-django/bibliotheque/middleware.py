"""Deux middlewares personnalisés (traitements transversaux).

1. ChronometreMiddleware : mesure le temps de traitement et l'expose dans
   l'en-tête de réponse ``X-Temps-Reponse-ms``.
2. JournalRequetesMiddleware : journalise méthode, chemin et statut de chaque requête.

Un middleware est un objet appelable qui enveloppe la vue : le code avant
``get_response`` s'exécute à l'aller (requête), le code après au retour (réponse).
"""
import logging
import time

journal = logging.getLogger("bibliotheque.requetes")


class ChronometreMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        debut = time.perf_counter()
        reponse = self.get_response(request)
        duree_ms = (time.perf_counter() - debut) * 1000
        reponse["X-Temps-Reponse-ms"] = f"{duree_ms:.1f}"
        return reponse


class JournalRequetesMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        reponse = self.get_response(request)
        journal.info("%s %s -> %s", request.method, request.path, reponse.status_code)
        return reponse
