"""Schémas Pydantic : validation des données entrantes et sortantes."""
from typing import Literal, Optional
from pydantic import BaseModel, Field

EMAIL_RE = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"


# ---------- Étudiants ----------
class EtudiantBase(BaseModel):
    nom: str = Field(min_length=2, max_length=50, examples=["Ahmed"])
    prenom: str = Field(min_length=2, max_length=50, examples=["Fatima"])
    email: str = Field(pattern=EMAIL_RE, examples=["fatima@example.com"])
    filiere: str = Field(min_length=2, max_length=50, examples=["SI"])


class EtudiantCreate(EtudiantBase):
    pass


class EtudiantUpdate(BaseModel):
    nom: Optional[str] = Field(default=None, min_length=2, max_length=50)
    prenom: Optional[str] = Field(default=None, min_length=2, max_length=50)
    email: Optional[str] = Field(default=None, pattern=EMAIL_RE)
    filiere: Optional[str] = Field(default=None, min_length=2, max_length=50)


class EtudiantOut(EtudiantBase):
    id: int


# ---------- Modules ----------
class ModuleBase(BaseModel):
    code: str = Field(pattern=r"^[A-Z]{3}\d{3}$", examples=["FWK101"])
    intitule: str = Field(min_length=3, max_length=100, examples=["Frameworks Python"])
    coefficient: float = Field(gt=0, le=10, examples=[3])


class ModuleCreate(ModuleBase):
    pass


class ModuleOut(ModuleBase):
    pass


# ---------- Notes ----------
class NoteBase(BaseModel):
    etudiant_id: int = Field(gt=0, examples=[1])
    module_code: str = Field(pattern=r"^[A-Z]{3}\d{3}$", examples=["FWK101"])
    valeur: float = Field(ge=0, le=20, description="Note comprise entre 0 et 20", examples=[14.5])
    session: Literal["normale", "rattrapage"] = "normale"


class NoteCreate(NoteBase):
    pass


class NoteUpdate(BaseModel):
    valeur: float = Field(ge=0, le=20)


class NoteOut(NoteBase):
    id: int


class MoyenneOut(BaseModel):
    etudiant_id: int
    nombre_modules: int
    moyenne: float
    mention: str


class ErreurOut(BaseModel):
    detail: str
