import pytest
from app import create_app
from app.services import seed

VALIDE = {"code": "C301", "batiment": "Bâtiment C", "capacite": 50, "equipements": ["Projecteur"]}


@pytest.fixture()
def client():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with app.app_context():
        seed()
    return app.test_client()


def test_liste(client):
    r = client.get("/api/salles")
    assert r.status_code == 200 and len(r.get_json()) == 4


def test_filtres(client):
    assert len(client.get("/api/salles?batiment=Bâtiment B").get_json()) == 2
    assert len(client.get("/api/salles?capacite_min=100").get_json()) == 1
    assert client.get("/api/salles?capacite_min=abc").status_code == 422


def test_consulter(client):
    r = client.get("/api/salles/1")
    assert r.status_code == 200 and r.get_json()["code"] == "A101"
    assert r.get_json()["equipements"] == ["Projecteur", "Tableau blanc"]


def test_introuvable(client):
    r = client.get("/api/salles/999")
    assert r.status_code == 404 and "erreur" in r.get_json()


def test_creer(client):
    r = client.post("/api/salles", json=VALIDE)
    assert r.status_code == 201 and r.get_json()["statut"] == "disponible"
    assert client.get("/api/salles").get_json().__len__() == 5


def test_creer_invalide(client):
    for corps in ({}, {**VALIDE, "capacite": 0}, {**VALIDE, "capacite": 501},
                  {**VALIDE, "code": "abc"}, {**VALIDE, "statut": "x"}, {**VALIDE, "inconnu": 1}):
        assert client.post("/api/salles", json=corps).status_code == 422


def test_creer_sans_json(client):
    assert client.post("/api/salles", data="pas du json").status_code == 422


def test_code_en_double(client):
    assert client.post("/api/salles", json={**VALIDE, "code": "A101"}).status_code == 409


def test_patch(client):
    r = client.patch("/api/salles/1", json={"capacite": 45})
    assert r.status_code == 200 and r.get_json()["capacite"] == 45 and r.get_json()["code"] == "A101"


def test_put_remplace(client):
    r = client.put("/api/salles/1", json=VALIDE)
    assert r.status_code == 200 and r.get_json()["code"] == "C301"
    assert client.put("/api/salles/1", json={"code": "C301"}).status_code == 422


def test_supprimer(client):
    assert client.delete("/api/salles/1").status_code == 204
    assert client.get("/api/salles/1").status_code == 404


def test_supprimer_salle_reservee_409(client):
    assert client.delete("/api/salles/2").status_code == 409


def test_pages_web(client):
    assert client.get("/").status_code == 302
    r = client.get("/salles")
    assert r.status_code == 200 and "A101" in r.get_data(as_text=True)
    assert client.get("/salles?batiment=Bâtiment B").status_code == 200
    assert "Projecteur" in client.get("/salles/1").get_data(as_text=True)
    assert client.get("/salles/999").status_code == 404
