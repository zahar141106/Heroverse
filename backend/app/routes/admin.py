
from flask import Blueprint, jsonify, request
from sqlalchemy import desc

from app.extensions import db
from app.models import (
    FavoriteCharacter,
    FavoriteComic,
    ReadingProgress,
    User
)
from app.routes.auth import get_current_user


admin = Blueprint("admin", __name__, url_prefix="/api/admin")


def require_admin():
    user = get_current_user()

    if user is None:
        return None, (jsonify({"error": "Authentication required"}), 401)

    if user.role != "admin":
        return None, (jsonify({"error": "Administrator access required"}), 403)

    return user, None


def serialize_user(user):
    data = user.to_dict()
    data["is_active"] = user.is_active
    return data


@admin.get("/users")
def get_users():
    current_admin, error = require_admin()

    if error:
        return error

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 50, type=int)

    page = max(page or 1, 1)
    per_page = min(max(per_page or 50, 1), 100)

    pagination = User.query.order_by(
        desc(User.created_at),
        desc(User.id)
    ).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    return jsonify({
        "ok": True,
        "users": [
            serialize_user(user)
            for user in pagination.items
        ],
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages
        }
    })


@admin.patch("/users/<int:user_id>")
def update_user(user_id):
    current_admin, error = require_admin()

    if error:
        return error

    if user_id == current_admin.id:
        return jsonify({
            "error": "You cannot change your own account through this endpoint"
        }), 403

    target = db.session.get(User, user_id)

    if target is None:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request body"}), 400

    if not data or not set(data.keys()).issubset({"role", "is_active"}):
        return jsonify({"error": "Invalid user fields"}), 400

    new_role = target.role
    new_is_active = target.is_active

    if "role" in data:
        if data["role"] not in {"user", "admin"}:
            return jsonify({"error": "Invalid role"}), 400

        new_role = data["role"]

    if "is_active" in data:
        if not isinstance(data["is_active"], bool):
            return jsonify({"error": "is_active must be a boolean"}), 400

        new_is_active = data["is_active"]

    was_active_admin = (
        target.role == "admin"
        and target.is_active
    )

    will_be_active_admin = (
        new_role == "admin"
        and new_is_active
    )

    if was_active_admin and not will_be_active_admin:
        active_admins = User.query.filter_by(
            role="admin",
            is_active=True
        ).count()

        if active_admins <= 1:
            return jsonify({
                "error": "The last active administrator cannot be demoted or blocked"
            }), 409

    target.role = new_role
    target.is_active = new_is_active

    db.session.commit()

    return jsonify({
        "ok": True,
        "user": serialize_user(target)
    })


@admin.delete("/users/<int:user_id>")
def delete_user(user_id):
    current_admin, error = require_admin()

    if error:
        return error

    if user_id == current_admin.id:
        return jsonify({
            "error": "You cannot delete your own account"
        }), 403

    target = db.session.get(User, user_id)

    if target is None:
        return jsonify({"error": "User not found"}), 404

    if target.role == "admin" and target.is_active:
        active_admins = User.query.filter_by(
            role="admin",
            is_active=True
        ).count()

        if active_admins <= 1:
            return jsonify({
                "error": "The last active administrator cannot be deleted"
            }), 409

    FavoriteCharacter.query.filter_by(
        user_id=target.id
    ).delete(synchronize_session=False)

    FavoriteComic.query.filter_by(
        user_id=target.id
    ).delete(synchronize_session=False)

    ReadingProgress.query.filter_by(
        user_id=target.id
    ).delete(synchronize_session=False)

    db.session.delete(target)
    db.session.commit()

    return jsonify({
        "ok": True,
        "message": "User deleted",
        "user_id": user_id
    })
