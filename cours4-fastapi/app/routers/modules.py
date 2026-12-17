from fastapi import APIRouter, Depends, HTTPException, Response, status
from ..dependencies import pagination
from ..schemas import ModuleCreate, ModuleOut
from ..store import Store, get_db

router = APIRouter(prefix="/modules", tags=["Modules"])


@router.get("", response_model=list[ModuleOut], summary="Lister les modules")
def lister(page: dict = Depends(pagination), store: Store = Depends(get_db)):
    return list(store.modules.values())[page["skip"]: page["skip"] + page["limit"]]


@router.post("", response_model=ModuleOut, status_code=status.HTTP_201_CREATED, summary="Créer un module")
def creer(data: ModuleCreate, store: Store = Depends(get_db)):
    if data.code in store.modules:
        raise HTTPException(409, "Ce code de module existe déjà")
    store.modules[data.code] = data.model_dump()
    return store.modules[data.code]


@router.get("/{code}", response_model=ModuleOut, summary="Consulter un module")
def consulter(code: str, store: Store = Depends(get_db)):
    if code not in store.modules:
        raise HTTPException(404, f"Module {code} introuvable")
    return store.modules[code]


@router.delete("/{code}", status_code=status.HTTP_204_NO_CONTENT, summary="Supprimer un module")
def supprimer(code: str, store: Store = Depends(get_db)):
    if code not in store.modules:
        raise HTTPException(404, f"Module {code} introuvable")
    if any(n["module_code"] == code for n in store.notes.values()):
        raise HTTPException(409, "Suppression impossible : des notes référencent ce module")
    del store.modules[code]
    return Response(status_code=204)
