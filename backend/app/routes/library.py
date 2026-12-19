from flask import Blueprint, jsonify, request, session

from app.extensions import db
from app.models import (
    Character,
    Comic,
    ComicPage,
    FavoriteCharacter,
    FavoriteComic,
    ReadingProgress,
    User
)


library = Blueprint("library", __name__)


def get_current_user():
    user_id = session.get("user_id")

    if user_id is None:
        return None

    user = db.session.get(User, user_id)

    if user is None or not user.is_active:
        session.clear()
        return None

    return user


def require_user():
    user = get_current_user()

    if user is None:
        return None, (jsonify({"error": "Authentication required"}), 401)

    return user, None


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
        "image_path": character.image_path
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
        "title": translation.title if translation else None,
        "description": translation.description if translation else None,
        "tag": translation.tag if translation else None
    }


@library.get("/api/library")
def get_library():
    user, error = require_user()

    if error:
        return error

    language = request.args.get("lang", "en").lower()

    favorite_characters = (
        db.session.query(Character)
        .join(
            FavoriteCharacter,
            FavoriteCharacter.character_id == Character.id
        )
        .filter(FavoriteCharacter.user_id == user.id)
        .order_by(FavoriteCharacter.created_at.desc())
        .all()
    )

    favorite_comics = (
        db.session.query(Comic)
        .join(
            FavoriteComic,
            FavoriteComic.comic_id == Comic.id
        )
        .filter(FavoriteComic.user_id == user.id)
        .order_by(FavoriteComic.created_at.desc())
        .all()
    )

    progress_records = (
        ReadingProgress.query
        .filter_by(user_id=user.id)
        .order_by(ReadingProgress.updated_at.desc())
        .all()
    )

    progress = []

    for record in progress_records:
        comic = db.session.get(Comic, record.comic_id)

        if comic is None:
            continue

        progress.append({
            "comic": serialize_comic(comic, language),
            "current_page_number": record.current_page_number,
            "is_completed": record.is_completed,
            "updated_at": (
                record.updated_at.isoformat()
                if record.updated_at
                else None
            )
        })

    return jsonify({
        "favorite_characters": [
            serialize_character(character, language)
            for character in favorite_characters
        ],
        "favorite_comics": [
            serialize_comic(comic, language)
            for comic in favorite_comics
        ],
        "reading_progress": progress
    })


@library.post("/api/library/favorites/characters/<slug>")
def add_favorite_character(slug):
    user, error = require_user()

    if error:
        return error

    character = Character.query.filter_by(slug=slug).first()

    if character is None:
        return jsonify({"error": "Character not found"}), 404

    favorite = FavoriteCharacter.query.filter_by(
        user_id=user.id,
        character_id=character.id
    ).first()

    if favorite is None:
        favorite = FavoriteCharacter(
            user_id=user.id,
            character_id=character.id
        )
        db.session.add(favorite)
        db.session.commit()

    return jsonify({
        "ok": True,
        "is_favorite": True,
        "character_id": character.id
    })


@library.delete("/api/library/favorites/characters/<slug>")
def remove_favorite_character(slug):
    user, error = require_user()

    if error:
        return error

    character = Character.query.filter_by(slug=slug).first()

    if character is None:
        return jsonify({"error": "Character not found"}), 404

    FavoriteCharacter.query.filter_by(
        user_id=user.id,
        character_id=character.id
    ).delete()

    db.session.commit()

    return jsonify({
        "ok": True,
        "is_favorite": False,
        "character_id": character.id
    })


@library.post("/api/library/favorites/comics/<slug>")
def add_favorite_comic(slug):
    user, error = require_user()

    if error:
        return error

    comic = Comic.query.filter_by(slug=slug).first()

    if comic is None:
        return jsonify({"error": "Comic not found"}), 404

    favorite = FavoriteComic.query.filter_by(
        user_id=user.id,
        comic_id=comic.id
    ).first()

    if favorite is None:
        favorite = FavoriteComic(
            user_id=user.id,
            comic_id=comic.id
        )
        db.session.add(favorite)
        db.session.commit()

    return jsonify({
        "ok": True,
        "is_favorite": True,
        "comic_id": comic.id
    })


@library.delete("/api/library/favorites/comics/<slug>")
def remove_favorite_comic(slug):
    user, error = require_user()

    if error:
        return error

    comic = Comic.query.filter_by(slug=slug).first()

    if comic is None:
        return jsonify({"error": "Comic not found"}), 404

    FavoriteComic.query.filter_by(
        user_id=user.id,
        comic_id=comic.id
    ).delete()

    db.session.commit()

    return jsonify({
        "ok": True,
        "is_favorite": False,
        "comic_id": comic.id
    })


@library.get("/api/comics/<slug>/pages")
def get_comic_pages(slug):
    comic = Comic.query.filter_by(slug=slug).first()

    if comic is None:
        return jsonify({"error": "Comic not found"}), 404

    pages = (
        ComicPage.query
        .filter_by(comic_id=comic.id)
        .order_by(ComicPage.page_number.asc())
        .all()
    )

    return jsonify({
        "comic": {
            "id": comic.id,
            "slug": comic.slug
        },
        "pages": [
            {
                "id": page.id,
                "page_number": page.page_number,
                "image_path": page.image_path
            }
            for page in pages
        ],
        "total_pages": len(pages)
    })


@library.get("/api/comics/<slug>/progress")
def get_comic_progress(slug):
    user, error = require_user()

    if error:
        return error

    comic = Comic.query.filter_by(slug=slug).first()

    if comic is None:
        return jsonify({"error": "Comic not found"}), 404

    progress = ReadingProgress.query.filter_by(
        user_id=user.id,
        comic_id=comic.id
    ).first()

    if progress is None:
        return jsonify({
            "exists": False,
            "current_page_number": 1,
            "is_completed": False
        })

    return jsonify({
        "exists": True,
        "current_page_number": progress.current_page_number,
        "is_completed": progress.is_completed,
        "updated_at": (
            progress.updated_at.isoformat()
            if progress.updated_at
            else None
        )
    })


@library.put("/api/comics/<slug>/progress")
def update_comic_progress(slug):
    user, error = require_user()

    if error:
        return error

    comic = Comic.query.filter_by(slug=slug).first()

    if comic is None:
        return jsonify({"error": "Comic not found"}), 404

    data = request.get_json(silent=True) or {}
    page_number = data.get("page_number")

    if (
        isinstance(page_number, bool)
        or not isinstance(page_number, int)
        or page_number < 1
    ):
        return jsonify({"error": "Invalid page number"}), 400

    pages = ComicPage.query.filter_by(
        comic_id=comic.id
    ).all()

    if not pages:
        return jsonify({"error": "Comic has no pages"}), 409

    page_numbers = {page.page_number for page in pages}

    if page_number not in page_numbers:
        return jsonify({"error": "Page not found"}), 404

    last_page = max(page_numbers)

    progress = ReadingProgress.query.filter_by(
        user_id=user.id,
        comic_id=comic.id
    ).first()

    if progress is None:
        progress = ReadingProgress(
            user_id=user.id,
            comic_id=comic.id
        )
        db.session.add(progress)

    progress.current_page_number = page_number
    progress.is_completed = page_number == last_page

    db.session.commit()

    return jsonify({
        "ok": True,
        "current_page_number": progress.current_page_number,
        "is_completed": progress.is_completed,
        "updated_at": (
            progress.updated_at.isoformat()
            if progress.updated_at
            else None
        )
    })