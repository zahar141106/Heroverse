
from flask import Blueprint, jsonify, request

from app.models import Character

api = Blueprint("api", __name__, url_prefix="/api")


def get_translation(translations, language):
    for translation in translations:
        if translation.language_code == language:
            return translation

    for translation in translations:
        if translation.language_code == "en":
            return translation

    return translations[0] if translations else None


def serialize_character(character, language):
    translation = get_translation(character.translations, language)

    return {
        "id": character.id,
        "slug": character.slug,
        "name": translation.name if translation else None,
        "alias": translation.alias if translation else None,
        "tagline": translation.tagline if translation else None,
        "biography": translation.biography if translation else None,
        "image_path": character.image_path,
        "model_path": character.model_path,
        "page_template": character.page_template,
        "theme_config": character.theme_config
    }


def serialize_section(section, language):
    translation = get_translation(section.translations, language)

    return {
        "id": section.id,
        "key": section.section_key,
        "visual_key": section.visual_key,
        "sort_order": section.sort_order,
        "display_date": section.display_date,
        "content": {
            "eyebrow": translation.eyebrow if translation else None,
            "title": translation.title if translation else None,
            "subtitle": translation.subtitle if translation else None,
            "body": translation.body if translation else None,
            "secondary_body": translation.secondary_body if translation else None,
            "reference_title": translation.reference_title if translation else None,
            "reference_detail": translation.reference_detail if translation else None
        },
        "facts": [
            {
                "id": fact.id,
                "key": fact.fact_key,
                "icon": fact.icon_key,
                "sort_order": fact.sort_order,
                "content": {
                    "label": (
                        fact_translation.label
                        if (fact_translation := get_translation(fact.translations, language))
                        else None
                    ),
                    "title": fact_translation.title if fact_translation else None,
                    "value": fact_translation.value if fact_translation else None,
                    "description": fact_translation.description if fact_translation else None
                }
            }
            for fact in section.facts
        ]
    }


def serialize_comic(comic, language):
    translation = get_translation(comic.translations, language)

    return {
        "id": comic.id,
        "slug": comic.slug,
        "issue_number": comic.issue_number,
        "publisher": comic.publisher,
        "publication_date": (
            comic.publication_date.isoformat()
            if comic.publication_date
            else None
        ),
        "cover_path": comic.cover_path,
        "external_url": comic.external_url,
        "creators": comic.creators,
        "artists": comic.artists,
        "title": translation.title if translation else None,
        "description": translation.description if translation else None,
        "tag": translation.tag if translation else None
    }


def serialize_universe(universe, language):
    translation = get_translation(universe.translations, language)

    return {
        "id": universe.id,
        "slug": universe.slug,
        "designation": universe.designation,
        "name": translation.name if translation else None,
        "description": translation.description if translation else None
    }


@api.get("/status")
def status():
    return jsonify({
        "ok": True,
        "service": "Heroverse API"
    })


@api.get("/characters")
def get_characters():
    language = request.args.get("lang", "en").lower()

    characters = Character.query.filter_by(
        status="published"
    ).order_by(Character.id.asc()).all()

    return jsonify({
        "language": language,
        "characters": [
            serialize_character(character, language)
            for character in characters
        ]
    })


@api.get("/characters/<slug>")
def get_character(slug):
    language = request.args.get("lang", "en").lower()

    character = Character.query.filter_by(
        slug=slug,
        status="published"
    ).first()

    if character is None:
        return jsonify({
            "error": "Character not found"
        }), 404

    return jsonify({
        "language": language,
        "character": serialize_character(character, language),
        "sections": [
            serialize_section(section, language)
            for section in character.sections
        ],
        "comics": [
            serialize_comic(comic, language)
            for comic in sorted(
                character.comics,
                key=lambda item: (
                    item.publication_date is None,
                    item.publication_date or ""
                )
            )
        ],
        "universes": [
            serialize_universe(universe, language)
            for universe in character.universes
        ]
    })
