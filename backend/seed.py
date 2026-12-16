from datetime import date

from app import create_app
from app.extensions import db
from app.models import (
    Character,
    CharacterTranslation,
    CharacterSection,
    CharacterSectionTranslation,
    CharacterFact,
    CharacterFactTranslation,
    Comic,
    ComicTranslation,
    Universe,
    UniverseTranslation
)


def get_or_create(model, filters, defaults=None):
    item = model.query.filter_by(**filters).first()

    if item is None:
        item = model(**filters, **(defaults or {}))
        db.session.add(item)
        db.session.flush()

    return item


def update_or_create_translation(model, filters, values):
    translation = model.query.filter_by(**filters).first()

    if translation is None:
        translation = model(**filters)

    for key, value in values.items():
        setattr(translation, key, value)

    db.session.add(translation)
    return translation


def seed_character():
    character = get_or_create(
        Character,
        {"slug": "tony-stark"},
        {
            "image_path": None,
            "model_path": None
        }
    )

    update_or_create_translation(
        CharacterTranslation,
        {
            "character_id": character.id,
            "language_code": "en"
        },
        {
            "name": "Tony Stark",
            "alias": "Iron Man",
            "tagline": "Genius. Billionaire. Inventor. Hero.",
            "biography": (
                "Anthony Edward Stark is a brilliant inventor, engineer, "
                "and industrialist. After building his first armored suit, "
                "he transformed himself from a weapons manufacturer into "
                "one of Earth's most influential defenders. As Iron Man, "
                "Stark combines extraordinary intellect, advanced "
                "technology, and an unbreakable determination to protect "
                "humanity."
            )
        }
    )

    return character


def seed_sections(character):
    sections_data = [
        {
            "key": "origin",
            "visual_key": "origin",
            "sort_order": 1,
            "display_date": "March 1963",
            "translation": {
                "eyebrow": "A LEGEND IS BORN",
                "title": "THE FIRST APPEARANCE",
                "subtitle": "The beginning of Iron Man.",
                "body": (
                    "Tony Stark made his debut in Tales of Suspense #39, "
                    "introducing a new kind of superhero — one whose "
                    "greatest weapon was his own mind."
                ),
                "secondary_body": (
                    "Created by Stan Lee, Larry Lieber, Don Heck, and "
                    "Jack Kirby, Iron Man became one of Marvel's most "
                    "recognizable characters."
                ),
                "reference_title": "TALES OF SUSPENSE",
                "reference_detail": "#39 · MARCH 1963"
            }
        },
        {
            "key": "identity",
            "visual_key": "identity",
            "sort_order": 2,
            "display_date": None,
            "translation": {
                "eyebrow": "BEHIND THE ARMOR",
                "title": "THE MAN. THE MACHINE.",
                "subtitle": "What makes Iron Man.",
                "body": (
                    "The armor is only an extension of the man inside it. "
                    "Tony Stark's greatest strengths are his intellect, "
                    "creativity, and ability to turn impossible ideas "
                    "into reality."
                ),
                "secondary_body": None,
                "reference_title": None,
                "reference_detail": None
            }
        },
        {
            "key": "multiverse",
            "visual_key": "multiverse",
            "sort_order": 3,
            "display_date": None,
            "translation": {
                "eyebrow": "BEYOND ONE REALITY",
                "title": "ACROSS THE MULTIVERSE",
                "subtitle": "Different worlds. Different destinies.",
                "body": (
                    "Tony Stark exists across multiple realities, "
                    "each offering a different interpretation of "
                    "the man behind the armor."
                ),
                "secondary_body": None,
                "reference_title": None,
                "reference_detail": None
            }
        },
        {
            "key": "legacy",
            "visual_key": "legacy",
            "sort_order": 4,
            "display_date": "April 2019",
            "translation": {
                "eyebrow": "A HERO'S LEGACY",
                "title": "PART OF SOMETHING GREATER",
                "subtitle": "The legacy of an Avenger.",
                "body": (
                    "Tony Stark's journey changed the Marvel Universe. "
                    "From a man who built weapons to a hero who gave "
                    "everything to protect others, his story became "
                    "a defining chapter in the history of the Avengers."
                ),
                "secondary_body": (
                    "His final chapter in Avengers: Endgame became "
                    "one of the defining moments of the Marvel "
                    "Cinematic Universe."
                ),
                "reference_title": "AVENGERS: ENDGAME",
                "reference_detail": "APRIL 2019"
            }
        },
        {
            "key": "comics",
            "visual_key": "comics",
            "sort_order": 5,
            "display_date": None,
            "translation": {
                "eyebrow": "THE ARCHIVE",
                "title": "ESSENTIAL READING",
                "subtitle": "Stories that defined Iron Man.",
                "body": (
                    "Explore some of the most influential comic book "
                    "stories featuring Tony Stark, from his first "
                    "appearance to the defining chapters of his legacy."
                ),
                "secondary_body": None,
                "reference_title": None,
                "reference_detail": None
            }
        }
    ]

    sections = {}

    for data in sections_data:
        section = get_or_create(
            CharacterSection,
            {
                "character_id": character.id,
                "section_key": data["key"]
            },
            {
                "visual_key": data["visual_key"],
                "sort_order": data["sort_order"],
                "display_date": data["display_date"]
            }
        )

        section.visual_key = data["visual_key"]
        section.sort_order = data["sort_order"]
        section.display_date = data["display_date"]

        update_or_create_translation(
            CharacterSectionTranslation,
            {
                "section_id": section.id,
                "language_code": "en"
            },
            data["translation"]
        )

        sections[data["key"]] = section

    return sections


def seed_facts(identity_section):
    facts_data = [
        {
            "key": "genius",
            "icon": "brain",
            "sort_order": 1,
            "translation": {
                "label": "INTELLECT",
                "title": "Genius",
                "value": "Genius-level intellect",
                "description": (
                    "An extraordinary mind capable of engineering "
                    "breakthroughs that redefine modern technology."
                )
            }
        },
        {
            "key": "arc-reactor",
            "icon": "zap",
            "sort_order": 2,
            "translation": {
                "label": "ENERGY",
                "title": "Arc Reactor",
                "value": "Clean energy",
                "description": (
                    "A revolutionary energy source that powers "
                    "his armor and keeps him alive."
                )
            }
        },
        {
            "key": "stark-industries",
            "icon": "building",
            "sort_order": 3,
            "translation": {
                "label": "LEGACY",
                "title": "Stark Industries",
                "value": "Technology empire",
                "description": (
                    "The industrial foundation behind Tony Stark's "
                    "technological influence and inventions."
                )
            }
        }
    ]

    for data in facts_data:
        fact = get_or_create(
            CharacterFact,
            {
                "section_id": identity_section.id,
                "fact_key": data["key"]
            },
            {
                "icon_key": data["icon"],
                "sort_order": data["sort_order"]
            }
        )

        fact.icon_key = data["icon"]
        fact.sort_order = data["sort_order"]

        update_or_create_translation(
            CharacterFactTranslation,
            {
                "fact_id": fact.id,
                "language_code": "en"
            },
            data["translation"]
        )


def seed_universes(character):
    universes_data = [
        {
            "slug": "earth-616",
            "designation": "Earth-616",
            "name": "Earth-616",
            "description": (
                "The primary Marvel Comics continuity and the "
                "main universe of Tony Stark's comic book history."
            )
        },
        {
            "slug": "mcu-earth-199999",
            "designation": "Earth-199999",
            "name": "Marvel Cinematic Universe",
            "description": (
                "The film continuity commonly designated Earth-199999 "
                "in Marvel's multiverse references. The MCU also uses "
                "Earth-616 as an in-universe designation."
            )
        },
        {
            "slug": "earth-1610",
            "designation": "Earth-1610",
            "name": "Ultimate Universe",
            "description": (
                "An alternate Marvel continuity featuring a different "
                "interpretation of Tony Stark and the Iron Man armor."
            )
        }
    ]

    universes = []

    for data in universes_data:
        universe = get_or_create(
            Universe,
            {"slug": data["slug"]},
            {"designation": data["designation"]}
        )

        universe.designation = data["designation"]

        update_or_create_translation(
            UniverseTranslation,
            {
                "universe_id": universe.id,
                "language_code": "en"
            },
            {
                "name": data["name"],
                "description": data["description"]
            }
        )

        universes.append(universe)

    character.universes = universes


def seed_comics(character):
    comics_data = [
        {
            "slug": "tales-of-suspense-39",
            "issue_number": 39,
            "publisher": "Marvel Comics",
            "publication_date": date(1963, 3, 1),
            "creators": "Stan Lee, Larry Lieber",
            "artists": "Don Heck, Jack Kirby",
            "title": "Tales of Suspense #39",
            "tag": "FIRST APPEARANCE",
            "cover_path": "/images/comics/tales-of-suspense-39.jpg",
            "description": (
                "The historic debut of Tony Stark and the original "
                "Iron Man, introducing one of Marvel's most iconic heroes."
            )
        },
        {
            "slug": "demon-in-a-bottle",
            "issue_number": None,
            "publisher": "Marvel Comics",
            "publication_date": date(1979, 1, 1),
            "creators": "David Michelinie, Bob Layton",
            "artists": "John Romita Jr.",
            "title": "Demon in a Bottle",
            "tag": "CHARACTER DEFINING",
            "cover_path": "/images/comics/demon-in-a-bottle.jpg",
            "description": (
                "A landmark storyline exploring Tony Stark's struggle "
                "with alcoholism and the personal cost of being Iron Man."
            )
        },
        {
            "slug": "extremis",
            "issue_number": None,
            "publisher": "Marvel Comics",
            "publication_date": date(2005, 1, 1),
            "creators": "Warren Ellis",
            "artists": "Adi Granov",
            "title": "Extremis",
            "tag": "MODERN CLASSIC",
            "cover_path": "/images/comics/extremis.jpg",
            "description": (
                "A defining modern Iron Man story that reimagines "
                "the relationship between Tony Stark and his armor."
            )
        },
        {
            "slug": "civil-war-ii",
            "issue_number": None,
            "publisher": "Marvel Comics",
            "publication_date": date(2016, 1, 1),
            "creators": "Brian Michael Bendis",
            "artists": "David Marquez",
            "title": "Civil War II",
            "tag": "MARVEL EVENT",
            "cover_path": "/images/comics/civil-war-ii.jpg",
            "description": (
                "A major Marvel event placing Tony Stark at the center "
                "of a conflict over prediction, responsibility, "
                "and the future of superhero intervention."
            )
        }
    ]

    comics = []

    for data in comics_data:
        comic = get_or_create(
            Comic,
            {"slug": data["slug"]}
        )

        comic.issue_number = data["issue_number"]
        comic.publisher = data["publisher"]
        comic.publication_date = data["publication_date"]
        comic.creators = data["creators"]
        comic.artists = data["artists"]
        comic.cover_path = data["cover_path"]

        update_or_create_translation(
            ComicTranslation,
            {
                "comic_id": comic.id,
                "language_code": "en"
            },
            {
                "title": data["title"],
                "tag": data["tag"],
                "description": data["description"]
            }
        )

        comics.append(comic)

    character.comics = comics


def seed():
    character = seed_character()
    sections = seed_sections(character)

    seed_facts(sections["identity"])
    seed_universes(character)
    seed_comics(character)

    db.session.commit()

    print("HeroVerse seed completed successfully.")
    print(f"Character: {character.slug}")
    print(f"Sections: {len(sections)}")
    print(f"Comics: {len(character.comics)}")
    print(f"Universes: {len(character.universes)}")


if __name__ == "__main__":
    app = create_app()

    with app.app_context():
        seed()
