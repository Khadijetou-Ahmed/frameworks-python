import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.store import Store, get_db


@pytest.fixture()
def client():
    store = Store()
    store.seed()
    app.dependency_overrides[get_db] = lambda: store
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_lister_etudiants(client):
    r = client.get("/etudiants")
    assert r.status_code == 200 and len(r.json()) == 3


def test_creer_etudiant_ok(client):
    r = client.post("/etudiants", json={"nom": "Test", "prenom": "Alice", "email": "alice@example.com", "filiere": "SI"})
    assert r.status_code == 201 and r.json()["id"] == 4


def test_email_invalide_422(client):
    r = client.post("/etudiants", json={"nom": "Test", "prenom": "Alice", "email": "pas-un-email", "filiere": "SI"})
    assert r.status_code == 422


def test_etudiant_inexistant_404(client):
    assert client.get("/etudiants/999").status_code == 404


def test_note_hors_bornes_422(client):
    for v in (-1, 20.5):
        r = client.post("/notes", json={"etudiant_id": 3, "module_code": "FWK101", "valeur": v})
        assert r.status_code == 422


def test_note_valide_201(client):
    r = client.post("/notes", json={"etudiant_id": 3, "module_code": "FWK101", "valeur": 13})
    assert r.status_code == 201


def test_note_doublon_409(client):
    r = client.post("/notes", json={"etudiant_id": 1, "module_code": "FWK101", "valeur": 10})
    assert r.status_code == 409


def test_note_module_inconnu_404(client):
    r = client.post("/notes", json={"etudiant_id": 1, "module_code": "ZZZ999", "valeur": 10})
    assert r.status_code == 404


def test_moyenne_ponderee(client):
    r = client.get("/etudiants/1/moyenne")
    assert r.status_code == 200
    assert r.json()["moyenne"] == 14.0  # (15*3 + 12.5*2) / 5


def test_suppression_etudiant_avec_notes_409(client):
    assert client.delete("/etudiants/1").status_code == 409


def test_suppression_etudiant_sans_notes_204(client):
    assert client.delete("/etudiants/3").status_code == 204


def test_code_module_invalide_422(client):
    r = client.post("/modules", json={"code": "abc", "intitule": "Test module", "coefficient": 2})
    assert r.status_code == 422


def test_openapi_disponible(client):
    r = client.get("/openapi.json")
    assert r.status_code == 200 and "/notes" in r.json()["paths"]
