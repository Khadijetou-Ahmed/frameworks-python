from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from ..dependencies import pagination
from ..schemas import NoteCreate, NoteOut, NoteUpdate
from ..store import Store, get_db

router = APIRouter(prefix="/notes", tags=["Notes"])


@router.get("", response_model=list[NoteOut], summary="Lister les notes")
def lister(module_code: Optional[str] = Query(None), page: dict = Depends(pagination), store: Store = Depends(get_db)):
    items = [n for n in store.notes.values() if module_code is None or n["module_code"] == module_code]
    return items[page["skip"]: page["skip"] + page["limit"]]


@router.post("", response_model=NoteOut, status_code=status.HTTP_201_CREATED, summary="Enregistrer une note")
def creer(data: NoteCreate, store: Store = Depends(get_db)):
    if data.etudiant_id not in store.etudiants:
        raise HTTPException(404, f"Étudiant {data.etudiant_id} introuvable")
    if data.module_code not in store.modules:
        raise HTTPException(404, f"Module {data.module_code} introuvable")
    if any(n["etudiant_id"] == data.etudiant_id and n["module_code"] == data.module_code and n["session"] == data.session
           for n in store.notes.values()):
        raise HTTPException(409, "Une note existe déjà pour cet étudiant, ce module et cette session")
    i = store.next_note_id()
    store.notes[i] = {"id": i, **data.model_dump()}
    return store.notes[i]


@router.get("/{note_id}", response_model=NoteOut, summary="Consulter une note")
def consulter(note_id: int, store: Store = Depends(get_db)):
    if note_id not in store.notes:
        raise HTTPException(404, f"Note {note_id} introuvable")
    return store.notes[note_id]


@router.patch("/{note_id}", response_model=NoteOut, summary="Corriger une note")
def corriger(note_id: int, data: NoteUpdate, store: Store = Depends(get_db)):
    if note_id not in store.notes:
        raise HTTPException(404, f"Note {note_id} introuvable")
    store.notes[note_id]["valeur"] = data.valeur
    return store.notes[note_id]


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Supprimer une note")
def supprimer(note_id: int, store: Store = Depends(get_db)):
    if note_id not in store.notes:
        raise HTTPException(404, f"Note {note_id} introuvable")
    del store.notes[note_id]
    return Response(status_code=204)
