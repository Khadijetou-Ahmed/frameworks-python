"""Stockage en mémoire (suffisant pour le TP ; remplaçable par une vraie base)."""
from itertools import count


class Store:
    def __init__(self):
        self.etudiants: dict[int, dict] = {}
        self.modules: dict[str, dict] = {}
        self.notes: dict[int, dict] = {}
        self._eid = count(1)
        self._nid = count(1)

    def next_etudiant_id(self) -> int:
        return next(self._eid)

    def next_note_id(self) -> int:
        return next(self._nid)

    def seed(self):
        """Données de test entièrement fictives."""
        for nom, prenom, filiere in [("Ahmed", "Fatima", "SI"), ("Salem", "Mariem", "SI"), ("Ould Sidi", "Cheikh", "RSC")]:
            i = self.next_etudiant_id()
            self.etudiants[i] = dict(id=i, nom=nom, prenom=prenom, email=f"{prenom.lower()}@example.com", filiere=filiere)
        self.modules["FWK101"] = dict(code="FWK101", intitule="Frameworks Python", coefficient=3)
        self.modules["BDD201"] = dict(code="BDD201", intitule="Bases de données NoSQL", coefficient=2)
        for e, m, v in [(1, "FWK101", 15), (1, "BDD201", 12.5), (2, "FWK101", 11)]:
            n = self.next_note_id()
            self.notes[n] = dict(id=n, etudiant_id=e, module_code=m, valeur=v, session="normale")


db = Store()
db.seed()


def get_db() -> Store:
    """Dépendance injectée dans les routes (remplaçable dans les tests)."""
    return db
