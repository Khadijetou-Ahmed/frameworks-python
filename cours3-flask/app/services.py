"""Règles métier et validation, isolées des routes (bonne pratique du cours)."""
import re
from . import db
from .models import Salle

CODE_RE = re.compile(r"^[A-Z]\d{2,3}$")
STATUTS = ("disponible", "reservee", "maintenance")
CHAMPS = {"code", "batiment", "capacite", "equipements", "statut"}


def valider(data, partiel=False):
    """Retourne (donnees_propres, None) ou (None, erreurs)."""
    if not isinstance(data, dict):
        return None, {"corps": "Un objet JSON est attendu"}
    erreurs, propre = {}, {}

    if not partiel:
        for champ in ("code", "batiment", "capacite"):
            if champ not in data:
                erreurs[champ] = "Champ obligatoire"

    if "code" in data:
        v = data["code"]
        if isinstance(v, str) and CODE_RE.match(v):
            propre["code"] = v
        else:
            erreurs["code"] = "Format attendu : une lettre majuscule + 2 ou 3 chiffres (ex. A101)"
    if "batiment" in data:
        v = data["batiment"]
        if isinstance(v, str) and 1 <= len(v.strip()) <= 50:
            propre["batiment"] = v.strip()
        else:
            erreurs["batiment"] = "Texte de 1 à 50 caractères attendu"
    if "capacite" in data:
        v = data["capacite"]
        if isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 500:
            propre["capacite"] = v
        else:
            erreurs["capacite"] = "Entier compris entre 1 et 500 attendu"
    if "equipements" in data:
        v = data["equipements"]
        if isinstance(v, list) and all(isinstance(e, str) and e.strip() and "," not in e for e in v):
            propre["equipements"] = ",".join(e.strip() for e in v)
        else:
            erreurs["equipements"] = "Liste de textes non vides attendue"
    if "statut" in data:
        if data["statut"] in STATUTS:
            propre["statut"] = data["statut"]
        else:
            erreurs["statut"] = f"Valeur attendue : {', '.join(STATUTS)}"
    for champ in set(data) - CHAMPS:
        erreurs[champ] = "Champ inconnu"

    return (None, erreurs) if erreurs else (propre, None)


def code_deja_pris(code, sauf_id=None):
    s = Salle.query.filter_by(code=code).first()
    return s is not None and s.id != sauf_id


def peut_supprimer(salle):
    """Règle métier : une salle réservée ne peut pas être supprimée."""
    return salle.statut != "reservee"


def seed():
    """Données de démonstration (fictives)."""
    if Salle.query.count():
        return
    for code, bat, cap, eq, st in [
        ("A101", "Bâtiment A", 40, "Projecteur,Tableau blanc", "disponible"),
        ("A102", "Bâtiment A", 60, "Projecteur,Climatisation", "reservee"),
        ("B201", "Bâtiment B", 120, "Projecteur,Sonorisation,Climatisation", "disponible"),
        ("B202", "Bâtiment B", 30, "Tableau blanc", "maintenance"),
    ]:
        db.session.add(Salle(code=code, batiment=bat, capacite=cap, equipements=eq, statut=st))
    db.session.commit()
