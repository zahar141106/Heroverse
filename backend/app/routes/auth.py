
import re
import secrets

from flask import Blueprint, jsonify, request, session
from sqlalchemy import func

from app.extensions import db
from app.models import User


auth = Blueprint("auth", __name__, url_prefix="/api/auth")


def get_current_user():
    user_id = session.get("user_id")

    if user_id is None:
        return None

    user = db.session.get(User, user_id)

    if user is None or not user.is_active:
        session.clear()
        return None

    return user


def user_response(user):
    return jsonify({
        "ok": True,
        "user": user.to_dict()
    })


@auth.get("/csrf")
def get_csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)

    return jsonify({
        "csrf_token": session["csrf_token"]
    })


@auth.post("/register")
def register():
    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    if not isinstance(password, str):
        return jsonify({"error": "Invalid password"}), 400

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify({"error": "Invalid email address"}), 400

    if len(email) > 255:
        return jsonify({"error": "Email is too long"}), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters"
        }), 400

    if len(password) > 128:
        return jsonify({"error": "Password is too long"}), 400

    existing_user = User.query.filter(
        func.lower(User.email) == email
    ).first()

    if existing_user:
        return jsonify({"error": "An account with this email already exists"}), 409

    user = User(
        email=email,
        role="user"
    )
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    session.clear()
    session["user_id"] = user.id
    session["csrf_token"] = secrets.token_urlsafe(32)

    return jsonify({
        "ok": True,
        "user": user.to_dict(),
        "csrf_token": session["csrf_token"]
    }), 201


@auth.post("/login")
def login():
    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    if not isinstance(password, str) or not email:
        return jsonify({"error": "Email and password are required"}), 400

    user = User.query.filter(
        func.lower(User.email) == email
    ).first()

    if user is None or not user.check_password(password):
        return jsonify({"error": "Invalid email or password"}), 401

    if not user.is_active:
        return jsonify({"error": "Account is disabled"}), 403

    session.clear()
    session["user_id"] = user.id
    session["csrf_token"] = secrets.token_urlsafe(32)

    return jsonify({
        "ok": True,
        "user": user.to_dict(),
        "csrf_token": session["csrf_token"]
    })


@auth.post("/logout")
def logout():
    session.clear()

    return jsonify({
        "ok": True,
        "message": "Logged out"
    })


@auth.get("/me")
def me():
    user = get_current_user()

    if user is None:
        return jsonify({
            "authenticated": False,
            "user": None
        })

    return jsonify({
        "authenticated": True,
        "user": user.to_dict()
    })
