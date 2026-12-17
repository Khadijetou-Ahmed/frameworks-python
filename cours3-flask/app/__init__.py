"""Fabrique d'application Flask (application factory)."""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI="sqlite:///salles.db",
        RESTFUL_JSON={"ensure_ascii": False},
    )
    if config:
        app.config.update(config)

    db.init_app(app)

    from .web import bp as web_bp      # interface HTML (Jinja)
    from .api import bp as api_bp      # API REST (Flask-RESTful)
    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    with app.app_context():
        from . import models  # noqa: F401
        db.create_all()
    return app
