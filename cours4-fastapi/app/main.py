from fastapi import FastAPI
from .routers import etudiants, modules, notes

app = FastAPI(
    title="API de gestion des notes",
    description="TP FastAPI – Cours 4, Master Systèmes d'Information, Université de Nouakchott. Données fictives.",
    version="1.0.0",
)
app.include_router(etudiants.router)
app.include_router(modules.router)
app.include_router(notes.router)


@app.get("/", tags=["Accueil"])
def accueil():
    return {"message": "API de gestion des notes", "docs": "/docs", "redoc": "/redoc", "openapi": "/openapi.json"}
