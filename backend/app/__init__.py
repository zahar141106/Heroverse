
from pathlib import Path
from flask import Flask, jsonify

from config import Config
from app.extensions import db, migrate


def create_app():
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_object(Config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)

    from app.models import Character, Comic, Universe
    from app.routes import api

    app.register_blueprint(api)

    @app.route("/health")
    def health():
        return jsonify({
            "ok": True,
            "service": "Heroverse API"
        })

    return app
