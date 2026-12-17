from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Categorie, Emprunt, Livre, Membre


def liste_livres(request):
    """Liste des livres, avec recherche (?q=) et filtre par catégorie (?categorie=)."""
    livres = Livre.objects.select_related("auteur", "categorie")
    q = request.GET.get("q", "").strip()
    categorie_id = request.GET.get("categorie", "")
    if q:
        livres = livres.filter(Q(titre__icontains=q) | Q(auteur__nom__icontains=q))
    if categorie_id.isdigit():
        livres = livres.filter(categorie_id=int(categorie_id))
    contexte = {
        "livres": livres,
        "categories": Categorie.objects.all(),
        "q": q,
        "categorie_id": categorie_id,
    }
    return render(request, "bibliotheque/liste.html", contexte)


def detail_livre(request, pk):
    livre = get_object_or_404(Livre.objects.select_related("auteur", "categorie"), pk=pk)
    contexte = {
        "livre": livre,
        "membres": Membre.objects.all(),
        "emprunts": livre.emprunts.select_related("membre"),
    }
    return render(request, "bibliotheque/detail.html", contexte)


@require_POST
def emprunter(request, pk):
    livre = get_object_or_404(Livre, pk=pk)
    membre = get_object_or_404(Membre, pk=request.POST.get("membre"))
    try:
        Emprunt.objects.create(livre=livre, membre=membre)
    except ValidationError as erreur:
        messages.error(request, " ".join(erreur.messages))
    else:
        messages.success(request, f"« {livre.titre} » emprunté par {membre}.")
    return redirect("detail_livre", pk=livre.pk)


@require_POST
def rendre(request, pk):
    emprunt = get_object_or_404(Emprunt, pk=pk, date_retour__isnull=True)
    emprunt.date_retour = timezone.localdate()
    emprunt.save()
    messages.success(request, f"« {emprunt.livre.titre} » a été rendu.")
    return redirect("liste_emprunts")


def liste_emprunts(request):
    emprunts = Emprunt.objects.select_related("livre", "membre")
    return render(request, "bibliotheque/emprunts.html", {"emprunts": emprunts})
