import re

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Character, CharacterTranslation, FavoriteCharacter
from app.routes.admin import require_admin


admin_characters = Blueprint(
    "admin_characters",
    __name__,
    url_prefix="/api/admin/characters"
)


TRANSLATION_FIELDS = {
    "name",
    "alias",
    "biography",
    "tagline"
}

ALLOWED_TEMPLATES = {
    "legacy",
    "generic"
}

ALLOWED_STATUSES = {
    "draft",
    "published"
}


def serialize_character(character):
    return {
        "id": character.id,
        "slug": character.slug,
        "image_path": character.image_path,
        "model_path": character.model_path,
        "page_template": character.page_template,
        "status": character.status,
        "theme_config": character.theme_config,
        "translations": [
            {
                "id": translation.id,
                "language_code": translation.language_code,
                "name": translation.name,
                "alias": translation.alias,
                "biography": translation.biography,
                "tagline": translation.tagline
            }
            for translation in character.translations
        ]
    }


def validate_slug(slug):
    return (
        isinstance(slug, str)
        and 1 <= len(slug) <= 150
        and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) is not None
    )


def validate_translations(translations, require_name=False):
    if not isinstance(translations, list) or not translations:
        return None, "At least one translation is required"

    prepared = []
    languages = set()

    for translation in translations:
        if not isinstance(translation, dict):
            return None, "Each translation must be an object"

        if not set(translation).issubset(TRANSLATION_FIELDS | {"language_code"}):
            return None, "Invalid translation fields"

        language = translation.get("language_code")

        if (
            not isinstance(language, str)
            or not re.fullmatch(r"[a-z]{2}(?:-[A-Z]{2})?", language)
        ):
            return None, "Invalid language code"

        if language in languages:
            return None, "Duplicate language code"

        languages.add(language)

        name = translation.get("name")

        if require_name and (
            not isinstance(name, str)
            or not name.strip()
            or len(name.strip()) > 150
        ):
            return None, "Every translation must have a valid name"

        if name is not None and (
            not isinstance(name, str)
            or len(name) > 150
        ):
            return None, "Invalid translation name"

        item = {"language_code": language}

        for field in TRANSLATION_FIELDS:
            value = translation.get(field)

            if value is not None and not isinstance(value, str):
                return None, f"{field} must be a string"

            if field == "alias" and value is not None and len(value) > 150:
                return None, "Alias is too long"

            if field == "tagline" and value is not None and len(value) > 255:
                return None, "Tagline is too long"

            if field == "biography" and value is not None and len(value) > 50000:
                return None, "Biography is too long"

            if field == "name" and value is not None and len(value) > 150:
                return None, "Name is too long"

            item[field] = value.strip() if value is not None else None

        prepared.append(item)

    return prepared, None


def apply_translations(character, translations):
    existing = {
        translation.language_code: translation
        for translation in character.translations
    }

    for data in translations:
        language = data["language_code"]
        translation = existing.get(language)

        if translation is None:
            translation = CharacterTranslation(
                character=character,
                language_code=language
            )
            db.session.add(translation)

        for field in TRANSLATION_FIELDS:
            if field in data:
                setattr(translation, field, data[field])


@admin_characters.get("")
def get_characters():
    current_admin, error = require_admin()

    if error:
        return error

    characters = Character.query.order_by(
        Character.id.desc()
    ).all()

    return jsonify({
        "ok": True,
        "characters": [
            serialize_character(character)
            for character in characters
        ]
    })


@admin_characters.post("")
def create_character():
    current_admin, error = require_admin()

    if error:
        return error

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request body"}), 400

    allowed_fields = {
        "slug",
        "image_path",
        "model_path",
        "page_template",
        "status",
        "theme_config",
        "translations"
    }

    if not set(data).issubset(allowed_fields):
        return jsonify({"error": "Invalid character fields"}), 400

    slug = data.get("slug")

    if not validate_slug(slug):
        return jsonify({
            "error": "Slug must contain lowercase letters, numbers and hyphens"
        }), 400

    if Character.query.filter_by(slug=slug).first():
        return jsonify({"error": "Character slug already exists"}), 409

    page_template = data.get("page_template", "generic")
    status = data.get("status", "draft")
    theme_config = data.get("theme_config", {})

    if page_template not in ALLOWED_TEMPLATES:
        return jsonify({"error": "Invalid page template"}), 400

    if status not in ALLOWED_STATUSES:
        return jsonify({"error": "Invalid character status"}), 400

    if not isinstance(theme_config, dict):
        return jsonify({"error": "theme_config must be an object"}), 400

    translations, validation_error = validate_translations(
        data.get("translations"),
        require_name=True
    )

    if validation_error:
        return jsonify({"error": validation_error}), 400

    image_path = data.get("image_path")
    model_path = data.get("model_path")

    if image_path is not None and not isinstance(image_path, str):
        return jsonify({"error": "image_path must be a string"}), 400

    if model_path is not None and not isinstance(model_path, str):
        return jsonify({"error": "model_path must be a string"}), 400

    if image_path is not None and len(image_path) > 255:
        return jsonify({"error": "image_path is too long"}), 400

    if model_path is not None and len(model_path) > 255:
        return jsonify({"error": "model_path is too long"}), 400

    character = Character(
        slug=slug,
        image_path=image_path,
        model_path=model_path,
        page_template=page_template,
        status=status,
        theme_config=theme_config
    )

    db.session.add(character)
    apply_translations(character, translations)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Could not create character"}), 409

    return jsonify({
        "ok": True,
        "character": serialize_character(character)
    }), 201


@admin_characters.get("/<int:character_id>")
def get_character(character_id):
    current_admin, error = require_admin()

    if error:
        return error

    character = db.session.get(Character, character_id)

    if character is None:
        return jsonify({"error": "Character not found"}), 404

    return jsonify({
        "ok": True,
        "character": serialize_character(character)
    })


@admin_characters.patch("/<int:character_id>")
def update_character(character_id):
    current_admin, error = require_admin()

    if error:
        return error

    character = db.session.get(Character, character_id)

    if character is None:
        return jsonify({"error": "Character not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Invalid request body"}), 400

    allowed_fields = {
        "slug",
        "image_path",
        "model_path",
        "page_template",
        "status",
        "theme_config",
        "translations"
    }

    if not set(data).issubset(allowed_fields):
        return jsonify({"error": "Invalid character fields"}), 400

    if "slug" in data:
        slug = data["slug"]

        if not validate_slug(slug):
            return jsonify({"error": "Invalid slug"}), 400

        existing = Character.query.filter(
            Character.slug == slug,
            Character.id != character.id
        ).first()

        if existing:
            return jsonify({"error": "Character slug already exists"}), 409

        character.slug = slug

    for field in ("image_path", "model_path"):
        if field in data:
            value = data[field]

            if value is not None and not isinstance(value, str):
                return jsonify({"error": f"{field} must be a string"}), 400

            if value is not None and len(value) > 255:
                return jsonify({"error": f"{field} is too long"}), 400

            setattr(character, field, value)

    if "page_template" in data:
        if data["page_template"] not in ALLOWED_TEMPLATES:
            return jsonify({"error": "Invalid page template"}), 400

        character.page_template = data["page_template"]

    if "status" in data:
        if data["status"] not in ALLOWED_STATUSES:
            return jsonify({"error": "Invalid character status"}), 400

        character.status = data["status"]

    if "theme_config" in data:
        if not isinstance(data["theme_config"], dict):
            return jsonify({"error": "theme_config must be an object"}), 400

        character.theme_config = data["theme_config"]

    if "translations" in data:
        translations, validation_error = validate_translations(
            data["translations"]
        )

        if validation_error:
            return jsonify({"error": validation_error}), 400

        apply_translations(character, translations)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Could not update character"}), 409

    return jsonify({
        "ok": True,
        "character": serialize_character(character)
    })


@admin_characters.delete("/<int:character_id>")
def delete_character(character_id):
    current_admin, error = require_admin()

    if error:
        return error

    character = db.session.get(Character, character_id)

    if character is None:
        return jsonify({"error": "Character not found"}), 404

    FavoriteCharacter.query.filter_by(
        character_id=character.id
    ).delete(synchronize_session=False)

    db.session.delete(character)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "Character cannot be deleted because related records exist"
        }), 409

    return jsonify({
        "ok": True,
        "message": "Character deleted",
        "character_id": character_id
    })
