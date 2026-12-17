from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from ..dependencies import etudiant_existant, pagination
from ..schemas import EtudiantCreate, EtudiantOut, EtudiantUpdate, MoyenneOut, NoteOut
from ..store import Store, get_db

router = APIRouter(prefix="/etudiants", tags=["Étudiants"])


@router.get("", response_model=list[EtudiantOut], summary="Lister les étudiants")
def lister(filiere: Optional[str] = Query(None), page: dict = Depends(pagination), store: Store = Depends(get_db)):
    items = [e for e in store.etudiants.values() if filiere is None or e["filiere"] == filiere]
    return items[page["skip"]: page["skip"] + page["limit"]]


@router.post("", response_model=EtudiantOut, status_code=status.HTTP_201_CREATED, summary="Créer un étudiant")
def creer(data: EtudiantCreate, store: Store = Depends(get_db)):
    if any(e["email"] == data.email for e in store.etudiants.values()):
        raise HTTPException(409, "Un étudiant avec cet email existe déjà")
    i = store.next_etudiant_id()
    store.etudiants[i] = {"id": i, **data.model_dump()}
    return store.etudiants[i]


@router.get("/{etudiant_id}", response_model=EtudiantOut, summary="Consulter un étudiant")
def consulter(etu: dict = Depends(etudiant_existant)):
    return etu


@router.put("/{etudiant_id}", response_model=EtudiantOut, summary="Remplacer un étudiant")
def remplacer(data: EtudiantCreate, etu: dict = Depends(etudiant_existant)):
    etu.update(data.model_dump())
    return etu


@router.patch("/{etudiant_id}", response_model=EtudiantOut, summary="Modifier partiellement")
def modifier(data: EtudiantUpdate, etu: dict = Depends(etudiant_existant)):
    etu.update(data.model_dump(exclude_unset=True))
    return etu


@router.delete("/{etudiant_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Supprimer un étudiant")
def supprimer(etu: dict = Depends(etudiant_existant), store: Store = Depends(get_db)):
    if any(n["etudiant_id"] == etu["id"] for n in store.notes.values()):
        raise HTTPException(409, "Suppression impossible : l'étudiant a des notes")
    del store.etudiants[etu["id"]]
    return Response(status_code=204)


@router.get("/{etudiant_id}/notes", response_model=list[NoteOut], summary="Notes d'un étudiant")
def notes_etudiant(etu: dict = Depends(etudiant_existant), store: Store = Depends(get_db)):
    return [n for n in store.notes.values() if n["etudiant_id"] == etu["id"]]


@router.get("/{etudiant_id}/moyenne", response_model=MoyenneOut, summary="Moyenne pondérée")
def moyenne(etu: dict = Depends(etudiant_existant), store: Store = Depends(get_db)):
    notes = [n for n in store.notes.values() if n["etudiant_id"] == etu["id"]]
    if not notes:
        raise HTTPException(404, "Aucune note pour cet étudiant")
    total = sum(n["valeur"] * store.modules[n["module_code"]]["coefficient"] for n in notes)
    coefs = sum(store.modules[n["module_code"]]["coefficient"] for n in notes)
    m = round(total / coefs, 2)
    mention = "Très bien" if m >= 16 else "Bien" if m >= 14 else "Assez bien" if m >= 12 else "Passable" if m >= 10 else "Ajourné"
    return MoyenneOut(etudiant_id=etu["id"], nombre_modules=len(notes), moyenne=m, mention=mention)
