from . import db


class Salle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(10), unique=True, nullable=False)
    batiment = db.Column(db.String(50), nullable=False)
    capacite = db.Column(db.Integer, nullable=False)
    equipements = db.Column(db.String(200), nullable=False, default="")
    statut = db.Column(db.String(20), nullable=False, default="disponible")

    def to_dict(self):
        return {
            "id": self.id,
            "code": self.code,
            "batiment": self.batiment,
            "capacite": self.capacite,
            "equipements": [e for e in self.equipements.split(",") if e],
            "statut": self.statut,
        }
