from fastapi import Depends, HTTPException, Query
from .store import Store, get_db


def pagination(skip: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100)) -> dict:
    """Paramètres de pagination partagés par les routes de liste."""
    return {"skip": skip, "limit": limit}


def etudiant_existant(etudiant_id: int, store: Store = Depends(get_db)) -> dict:
    """Retourne l'étudiant ou lève 404."""
    if etudiant_id not in store.etudiants:
        raise HTTPException(404, f"Étudiant {etudiant_id} introuvable")
    return store.etudiants[etudiant_id]
