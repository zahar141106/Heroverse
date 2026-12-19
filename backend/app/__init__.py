
import hmac
from pathlib import Path

import click
from flask import Flask, jsonify, request
from sqlalchemy import func

from config import Config
from app.extensions import db, migrate


def create_app():
    app = Flask(__name__, instance_relative_config=True)

    app.config.from_object(Config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)

    from app.models import Character, Comic, Universe, User
    from app.routes import api, auth
    from app.routes.admin import admin
    from app.routes.admin_characters import admin_characters
    from app.routes.library import library

    app.register_blueprint(api)
    app.register_blueprint(auth)
    app.register_blueprint(library)
    app.register_blueprint(admin)
    app.register_blueprint(admin_characters)

    @app.before_request
    def protect_api_requests():
        if not request.path.startswith("/api/"):
            return None

        if request.method in {"GET", "HEAD", "OPTIONS"}:
            return None

        expected_token = request.headers.get("X-CSRF-Token", "")
        session_token = request.cookies.get("session")

        if not expected_token or not session_token:
            return jsonify({"error": "CSRF token is missing"}), 403

        from flask import session

        stored_token = session.get("csrf_token")

        if not stored_token or not hmac.compare_digest(
            expected_token,
            stored_token
        ):
            return jsonify({"error": "Invalid CSRF token"}), 403

        return None

    @app.route("/health")
    def health():
        return jsonify({
            "ok": True,
            "service": "Heroverse API"
        })

    @app.cli.command("create-admin")
    def create_admin():
        email = click.prompt("Administrator email").strip().lower()
        password = click.prompt(
            "Administrator password",
            hide_input=True,
            confirmation_prompt=True
        )

        if len(password) < 12:
            raise click.ClickException(
                "Administrator password must contain at least 12 characters"
            )

        existing_user = User.query.filter(
            func.lower(User.email) == email
        ).first()

        if existing_user:
            raise click.ClickException(
                "An account with this email already exists"
            )

        admin_user = User(
            email=email,
            role="admin"
        )
        admin_user.set_password(password)

        db.session.add(admin_user)
        db.session.commit()

        click.echo(f"Administrator created: {email}")

    return app
