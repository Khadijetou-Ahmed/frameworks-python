"""Blueprint « salles » : interface web (consultation)."""
from flask import Blueprint, redirect, render_template, request, url_for
from .. import db
from ..models import Salle

bp = Blueprint("salles", __name__)


@bp.route("/")
def accueil():
    return redirect(url_for("salles.liste"))


@bp.route("/salles")
def liste():
    batiment = request.args.get("batiment", "")
    q = Salle.query
    if batiment:
        q = q.filter_by(batiment=batiment)
    batiments = [b for (b,) in db.session.query(Salle.batiment).distinct().order_by(Salle.batiment)]
    return render_template("liste.html", salles=q.order_by(Salle.code).all(), batiments=batiments, batiment=batiment)


@bp.route("/salles/<int:salle_id>")
def detail(salle_id):
    salle = db.get_or_404(Salle, salle_id)
    return render_template("detail.html", salle=salle, equipements=salle.to_dict()["equipements"])
