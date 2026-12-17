"""API REST avec Flask-RESTful : une classe de ressource par endpoint.

Note : l'ancienne interface `reqparse` est dépréciée ; la validation est donc
réalisée par le module `services` (fonction `valider`).
"""
from flask import Blueprint, request
from flask_restful import Api, Resource
from .. import db
from ..models import Salle
from ..services import code_deja_pris, peut_supprimer, valider

bp = Blueprint("api", __name__)
api = Api(bp)


def _invalide(details):
    return {"erreur": "Données invalides", "details": details}, 422


def _introuvable(salle_id):
    return {"erreur": f"Salle {salle_id} introuvable"}, 404


def _conflit(code):
    return {"erreur": f"Le code {code} est déjà utilisé"}, 409


class SalleListe(Resource):
    def get(self):
        q = Salle.query
        if request.args.get("batiment"):
            q = q.filter_by(batiment=request.args["batiment"])
        if request.args.get("statut"):
            q = q.filter_by(statut=request.args["statut"])
        cap = request.args.get("capacite_min")
        if cap is not None:
            if not cap.isdigit():
                return _invalide({"capacite_min": "Entier attendu"})
            q = q.filter(Salle.capacite >= int(cap))
        return [s.to_dict() for s in q.order_by(Salle.code).all()], 200

    def post(self):
        propre, erreurs = valider(request.get_json(silent=True))
        if erreurs:
            return _invalide(erreurs)
        if code_deja_pris(propre["code"]):
            return _conflit(propre["code"])
        salle = Salle(**propre)
        db.session.add(salle)
        db.session.commit()
        return salle.to_dict(), 201


class SalleDetail(Resource):
    def get(self, salle_id):
        salle = db.session.get(Salle, salle_id)
        return (salle.to_dict(), 200) if salle else _introuvable(salle_id)

    def _modifier(self, salle_id, partiel):
        salle = db.session.get(Salle, salle_id)
        if not salle:
            return _introuvable(salle_id)
        propre, erreurs = valider(request.get_json(silent=True), partiel=partiel)
        if erreurs:
            return _invalide(erreurs)
        if "code" in propre and code_deja_pris(propre["code"], sauf_id=salle.id):
            return _conflit(propre["code"])
        if not partiel:  # PUT : remplacement complet
            propre.setdefault("equipements", "")
            propre.setdefault("statut", "disponible")
        for champ, valeur in propre.items():
            setattr(salle, champ, valeur)
        db.session.commit()
        return salle.to_dict(), 200

    def put(self, salle_id):
        return self._modifier(salle_id, partiel=False)

    def patch(self, salle_id):
        return self._modifier(salle_id, partiel=True)

    def delete(self, salle_id):
        salle = db.session.get(Salle, salle_id)
        if not salle:
            return _introuvable(salle_id)
        if not peut_supprimer(salle):
            return {"erreur": "Suppression impossible : la salle est réservée"}, 409
        db.session.delete(salle)
        db.session.commit()
        return "", 204


api.add_resource(SalleListe, "/salles")
api.add_resource(SalleDetail, "/salles/<int:salle_id>")
