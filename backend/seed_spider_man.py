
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


def set_translation(model, filters, values):
    translation = model.query.filter_by(**filters).first()

    if translation is None:
        translation = model(**filters)

    for key, value in values.items():
        setattr(translation, key, value)

    db.session.add(translation)


def seed_character():
    character = get_or_create(
        Character,
        {"slug": "spider-man"},
        {
            "image_path": None,
            "model_path": "/models/spider-man/spider-man.glb"
        }
    )

    character.model_path = "/models/spider-man/spider-man.glb"

    translations = {
        "en": {
            "name": "Peter Parker",
            "alias": "Spider-Man",
            "tagline": "Friendly Neighborhood. Extraordinary Hero.",
            "biography": (
                "Peter Parker is a brilliant young photographer and "
                "scientist who gained extraordinary abilities after "
                "being bitten by a radioactive spider. Guided by the "
                "lesson that great power comes with great responsibility, "
                "he became Spider-Man, protecting New York while balancing "
                "the challenges of an ordinary life."
            )
        },
        "ru": {
            "name": "РџРёС‚РµСЂ РџР°СЂРєРµСЂ",
            "alias": "Р§РµР»РѕРІРµРє-РїР°СѓРє",
            "tagline": "Р”СЂСѓР¶РµР»СЋР±РЅС‹Р№ СЃРѕСЃРµРґ. РќРµРѕР±С‹РєРЅРѕРІРµРЅРЅС‹Р№ РіРµСЂРѕР№.",
            "biography": (
                "РџРёС‚РµСЂ РџР°СЂРєРµСЂ вЂ” С‚Р°Р»Р°РЅС‚Р»РёРІС‹Р№ РјРѕР»РѕРґРѕР№ С„РѕС‚РѕРіСЂР°С„ Рё СѓС‡С‘РЅС‹Р№, "
                "РїРѕР»СѓС‡РёРІС€РёР№ РЅРµРѕР±С‹РєРЅРѕРІРµРЅРЅС‹Рµ СЃРїРѕСЃРѕР±РЅРѕСЃС‚Рё РїРѕСЃР»Рµ СѓРєСѓСЃР° "
                "СЂР°РґРёРѕР°РєС‚РёРІРЅРѕРіРѕ РїР°СѓРєР°. РЈСЃРІРѕРёРІ, С‡С‚Рѕ СЃ РІРµР»РёРєРѕР№ СЃРёР»РѕР№ "
                "РїСЂРёС…РѕРґРёС‚ Рё РІРµР»РёРєР°СЏ РѕС‚РІРµС‚СЃС‚РІРµРЅРЅРѕСЃС‚СЊ, РѕРЅ СЃС‚Р°Р» Р§РµР»РѕРІРµРєРѕРј-РїР°СѓРєРѕРј "
                "Рё РЅР°С‡Р°Р» Р·Р°С‰РёС‰Р°С‚СЊ РќСЊСЋ-Р™РѕСЂРє, СЃРѕРІРјРµС‰Р°СЏ Р¶РёР·РЅСЊ СЃСѓРїРµСЂРіРµСЂРѕСЏ "
                "СЃ РѕР±С‹С‡РЅС‹РјРё РїРѕРІСЃРµРґРЅРµРІРЅС‹РјРё Р·Р°Р±РѕС‚Р°РјРё."
            )
        }
    }

    for language, values in translations.items():
        set_translation(
            CharacterTranslation,
            {
                "character_id": character.id,
                "language_code": language
            },
            values
        )

    return character


def seed_sections(character):
    sections_data = [
        {
            "key": "origin",
            "visual_key": "origin",
            "sort_order": 1,
            "display_date": "August 1962",
            "translations": {
                "en": {
                    "eyebrow": "A HERO IS BORN",
                    "title": "THE FIRST APPEARANCE",
                    "subtitle": "The beginning of Spider-Man.",
                    "body": (
                        "Peter Parker made his debut in Amazing Fantasy #15 "
                        "in August 1962. A teenager gained incredible powers "
                        "and learned a lesson that would define his entire life."
                    ),
                    "secondary_body": (
                        "Created by Stan Lee and Steve Ditko, Spider-Man "
                        "became one of the most recognizable superheroes "
                        "in comic book history."
                    ),
                    "reference_title": "AMAZING FANTASY",
                    "reference_detail": "#15 В· AUGUST 1962"
                },
                "ru": {
                    "eyebrow": "Р РћР–Р”Р•РќРР• Р“Р•Р РћРЇ",
                    "title": "РџР•Р Р’РћР• РџРћРЇР’Р›Р•РќРР•",
                    "subtitle": "РќР°С‡Р°Р»Рѕ РёСЃС‚РѕСЂРёРё Р§РµР»РѕРІРµРєР°-РїР°СѓРєР°.",
                    "body": (
                        "РџРёС‚РµСЂ РџР°СЂРєРµСЂ РІРїРµСЂРІС‹Рµ РїРѕСЏРІРёР»СЃСЏ РІ РєРѕРјРёРєСЃРµ Amazing Fantasy "
                        "в„– 15 РІ Р°РІРіСѓСЃС‚Рµ 1962 РіРѕРґР°. РћР±С‹С‡РЅС‹Р№ РїРѕРґСЂРѕСЃС‚РѕРє РїРѕР»СѓС‡РёР» "
                        "РЅРµРѕР±С‹РєРЅРѕРІРµРЅРЅС‹Рµ СЃРїРѕСЃРѕР±РЅРѕСЃС‚Рё Рё СѓСЃРІРѕРёР» СѓСЂРѕРє, РѕРїСЂРµРґРµР»РёРІС€РёР№ "
                        "РІСЃСЋ РµРіРѕ РґР°Р»СЊРЅРµР№С€СѓСЋ Р¶РёР·РЅСЊ."
                    ),
                    "secondary_body": (
                        "РЎРѕР·РґР°РЅРЅС‹Р№ РЎС‚СЌРЅРѕРј Р›Рё Рё РЎС‚РёРІРѕРј Р”РёС‚РєРѕ, Р§РµР»РѕРІРµРє-РїР°СѓРє "
                        "СЃС‚Р°Р» РѕРґРЅРёРј РёР· СЃР°РјС‹С… СѓР·РЅР°РІР°РµРјС‹С… СѓРїРµСЂРіРµСЂРѕРµРІ "
                        "РІ РёСЃС‚РѕСЂРёРё РєРѕРјРёРєСЃРѕРІ."
                    ),
                    "reference_title": "AMAZING FANTASY",
                    "reference_detail": "в„– 15 В· РђР’Р“РЈРЎРў 1962"
                }
            }
        },
        {
            "key": "identity",
            "visual_key": "identity",
            "sort_order": 2,
            "display_date": None,
            "translations": {
                "en": {
                    "eyebrow": "BEHIND THE MASK",
                    "title": "THE BOY. THE HERO.",
                    "subtitle": "What makes Spider-Man.",
                    "body": (
                        "Behind the mask is Peter Parker: a curious mind, "
                        "a strong sense of responsibility, and a young man "
                        "who never stops trying to do the right thing."
                    ),
                    "secondary_body": None,
                    "reference_title": None,
                    "reference_detail": None
                },
                "ru": {
                    "eyebrow": "Р—Рђ РњРђРЎРљРћР™",
                    "title": "РџРђР Р•РќР¬. Р“Р•Р РћР™.",
                    "subtitle": "Р§С‚Рѕ РґРµР»Р°РµС‚ Р§РµР»РѕРІРµРєР°-РїР°СѓРєР° РѕСЃРѕР±РµРЅРЅС‹Рј.",
                    "body": (
                        "Р—Р° РјР°СЃРєРѕР№ СЃРєСЂС‹РІР°РµС‚СЃСЏ РџРёС‚РµСЂ РџР°СЂРєРµСЂ: РїС‹С‚Р»РёРІС‹Р№ СѓРј, "
                        "РѕР±РѕСЃС‚СЂС‘РЅРЅРѕРµ С‡СѓРІСЃС‚РІРѕ РѕС‚РІРµС‚СЃС‚РІРµРЅРЅРѕСЃС‚Рё Рё С‡РµР»РѕРІРµРє, "
                        "РєРѕС‚РѕСЂС‹Р№ РїСЂРѕРґРѕР»Р¶Р°РµС‚ СЃС‚Р°СЂР°С‚СЊСЃСЏ РїРѕСЃС‚СѓРїР°С‚СЊ РїСЂР°РІРёР»СЊРЅРѕ, "
                        "РЅРµСЃРјРѕС‚СЂСЏ РЅР° Р»СЋР±С‹Рµ С‚СЂСѓРґРЅРѕСЃС‚Рё."
                    ),
                    "secondary_body": None,
                    "reference_title": None,
                    "reference_detail": None
                }
            }
        },
        {
            "key": "multiverse",
            "visual_key": "multiverse",
            "sort_order": 3,
            "display_date": None,
            "translations": {
                "en": {
                    "eyebrow": "BEYOND ONE WORLD",
                    "title": "ACROSS THE SPIDER-VERSE",
                    "subtitle": "Different worlds. Different Spider-Men.",
                    "body": (
                        "Peter Parker's story has been reimagined across "
                        "multiple realities. From classic comic book adventures "
                        "to cinematic interpretations, every universe offers "
                        "a different perspective on the friendly neighborhood hero."
                    ),
                    "secondary_body": None,
                    "reference_title": None,
                    "reference_detail": None
                },
                "ru": {
                    "eyebrow": "Р—Рђ РџР Р•Р”Р•Р›РђРњР РћР”РќРћР“Рћ РњРР Рђ",
                    "title": "РЎРљР’РћР—Р¬ РџРђРЈР§Р¬Р® Р’РЎР•Р›Р•РќРќРЈР®",
                    "subtitle": "Р Р°Р·РЅС‹Рµ РјРёСЂС‹. Р Р°Р·РЅС‹Рµ Р›СЋРґРё-РїР°СѓРєРё.",
                    "body": (
                        "РСЃС‚РѕСЂРёСЏ РџРёС‚РµСЂР° РџР°СЂРєРµСЂР° РїРѕР»СѓС‡РёР»Р° РјРЅРѕР¶РµСЃС‚РІРѕ "
                        "РёРЅС‚РµСЂРїСЂРµС‚Р°С†РёР№ РІ СЂР°Р·РЅС‹С… СЂРµР°Р»СЊРЅРѕСЃС‚СЏС…. РћС‚ РєР»Р°СЃСЃРёС‡РµСЃРєРёС… "
                        "РєРѕРјРёРєСЃРѕРІ РґРѕ РєРёРЅРѕР°РґР°РїС‚Р°С†РёР№ вЂ” РєР°Р¶РґР°СЏ РІСЃРµР»РµРЅРЅР°СЏ "
                        "РїРѕ-СЃРІРѕРµРјСѓ СЂР°СЃРєСЂС‹РІР°РµС‚ РѕР±СЂР°Р· РґСЂСѓР¶РµР»СЋР±РЅРѕРіРѕ СЃРѕСЃРµРґР°."
                    ),
                    "secondary_body": None,
                    "reference_title": None,
                    "reference_detail": None
                }
            }
        },
        {
            "key": "legacy",
            "visual_key": "legacy",
            "sort_order": 4,
            "display_date": None,
            "translations": {
                "en": {
                    "eyebrow": "A LASTING LEGACY",
                    "title": "WITH GREAT RESPONSIBILITY",
                    "subtitle": "The hero behind the mask.",
                    "body": (
                        "Spider-Man's legacy is built on courage, sacrifice, "
                        "and the belief that anyone can make a difference. "
                        "Despite personal loss and impossible challenges, "
                        "Peter Parker always finds a reason to keep going."
                    ),
                    "secondary_body": (
                        "His story has inspired generations of readers "
                        "and established Spider-Man as one of Marvel's "
                        "most enduring heroes."
                    ),
                    "reference_title": "THE SPIDER-MAN LEGACY",
                    "reference_detail": "SINCE 1962"
                },
                "ru": {
                    "eyebrow": "РќРђРЎР›Р•Р”РР• Р“Р•Р РћРЇ",
                    "title": "РЎ Р’Р•Р›РРљРћР™ РЎРР›РћР™",
                    "subtitle": "Р“РµСЂРѕР№ Р·Р° РјР°СЃРєРѕР№.",
                    "body": (
                        "РќР°СЃР»РµРґРёРµ Р§РµР»РѕРІРµРєР°-РїР°СѓРєР° РѕСЃРЅРѕРІР°РЅРѕ РЅР° СЃРјРµР»РѕСЃС‚Рё, "
                        "СЃР°РјРѕРїРѕР¶РµСЂС‚РІРѕРІР°РЅРёРё Рё РІРµСЂРµ РІ С‚Рѕ, С‡С‚Рѕ РєР°Р¶РґС‹Р№ СЃРїРѕСЃРѕР±РµРЅ "
                        "РёР·РјРµРЅРёС‚СЊ РјРёСЂ Рє Р»СѓС‡С€РµРјСѓ. РќРµСЃРјРѕС‚СЂСЏ РЅР° РїРѕС‚РµСЂРё Рё "
                        "РЅРµРІРѕР·РјРѕР¶РЅС‹Рµ РёСЃРїС‹С‚Р°РЅРёСЏ, РџРёС‚РµСЂ РџР°СЂРєРµСЂ РІСЃРµРіРґР° "
                        "РЅР°С…РѕРґРёС‚ СЃРёР»С‹ РїСЂРѕРґРѕР»Р¶Р°С‚СЊ Р±РѕСЂСЊР±Сѓ."
                    ),
                    "secondary_body": (
                        "Р•РіРѕ РёСЃС‚РѕСЂРёСЏ РІРґРѕС…РЅРѕРІР»СЏРµС‚ РїРѕРєРѕР»РµРЅРёСЏ С‡РёС‚Р°С‚РµР»РµР№ "
                        "Рё СЃРґРµР»Р°Р»Р° Р§РµР»РѕРІРµРєР°-РїР°СѓРєР° РѕРґРЅРёРј РёР· СЃР°РјС‹С… "
                        "Р·РЅР°С‡РёРјС‹С… РіРµСЂРѕРµРІ Marvel."
                    ),
                    "reference_title": "РќРђРЎР›Р•Р”РР• Р§Р•Р›РћР’Р•РљРђ-РџРђРЈРљРђ",
                    "reference_detail": "РЎ 1962 Р“РћР”Рђ"
                }
            }
        },
        {
            "key": "comics",
            "visual_key": "comics",
            "sort_order": 5,
            "display_date": None,
            "translations": {
                "en": {
                    "eyebrow": "THE ARCHIVE",
                    "title": "ESSENTIAL READING",
                    "subtitle": "Stories that defined Spider-Man.",
                    "body": (
                        "Discover the comic book stories that shaped "
                        "Peter Parker's journey, from his first appearance "
                        "to some of the most influential chapters "
                        "in Spider-Man history."
                    ),
                    "secondary_body": None,
                    "reference_title": None,
                    "reference_detail": None
                },
                "ru": {
                    "eyebrow": "РђР РҐРР’",
                    "title": "РљР›Р®Р§Р•Р’Р«Р• РРЎРўРћР РР",
                    "subtitle": "РљРѕРјРёРєСЃС‹, РѕРїСЂРµРґРµР»РёРІС€РёРµ Р§РµР»РѕРІРµРєР°-РїР°СѓРєР°.",
                    "body": (
                        "РџРѕР·РЅР°РєРѕРјСЊС‚РµСЃСЊ СЃ РєРѕРјРёРєСЃР°РјРё, РєРѕС‚РѕСЂС‹Рµ СЃС„РѕСЂРјРёСЂРѕРІР°Р»Рё "
                        "РёСЃС‚РѕСЂРёСЋ РџРёС‚РµСЂР° РџР°СЂРєРµСЂР°: РѕС‚ РµРіРѕ РїРµСЂРІРѕРіРѕ РїРѕСЏРІР»РµРЅРёСЏ "
                        "РґРѕ СЃР°РјС‹С… Р·РЅР°С‡РёРјС‹С… РіР»Р°РІ РїСЂРёРєР»СЋС‡РµРЅРёР№ Р§РµР»РѕРІРµРєР°-РїР°СѓРєР°."
                    ),
                    "secondary_body": None,
                    "reference_title": None,
                    "reference_detail": None
                }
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

        for language, values in data["translations"].items():
            set_translation(
                CharacterSectionTranslation,
                {
                    "section_id": section.id,
                    "language_code": language
                },
                values
            )

        sections[data["key"]] = section

    return sections


def seed_facts(identity_section):
    facts_data = [
        {
            "key": "spider-powers",
            "icon": "activity",
            "sort_order": 1,
            "translations": {
                "en": {
                    "label": "ABILITIES",
                    "title": "Spider Physiology",
                    "value": "Enhanced strength and agility",
                    "description": (
                        "Superhuman strength, speed, reflexes, and "
                        "coordination inherited from the radioactive spider."
                    )
                },
                "ru": {
                    "label": "РЎРџРћРЎРћР‘РќРћРЎРўР",
                    "title": "Р¤РёР·РёРѕР»РѕРіРёСЏ РїР°СѓРєР°",
                    "value": "РЎРёР»Р° Рё Р»РѕРІРєРѕСЃС‚СЊ",
                    "description": (
                        "РЎРІРµСЂС…С‡РµР»РѕРІРµС‡РµСЃРєР°СЏ СЃРёР»Р°, СЃРєРѕСЂРѕСЃС‚СЊ, СЂРµР°РєС†РёСЏ "
                        "Рё РєРѕРѕСЂРґРёРЅР°С†РёСЏ, РїРѕР»СѓС‡РµРЅРЅС‹Рµ РїРѕСЃР»Рµ СѓРєСѓСЃР° РїР°СѓРєР°."
                    )
                }
            }
        },
        {
            "key": "spider-sense",
            "icon": "radio",
            "sort_order": 2,
            "translations": {
                "en": {
                    "label": "INSTINCT",
                    "title": "Spider-Sense",
                    "value": "Danger awareness",
                    "description": (
                        "An extraordinary sixth sense that warns Peter "
                        "of approaching danger."
                    )
                },
                "ru": {
                    "label": "РРќРЎРўРРќРљРў",
                    "title": "РџР°СѓС‡СЊРµ С‡СѓС‚СЊС‘",
                    "value": "Р§СѓРІСЃС‚РІРѕ РѕРїР°СЃРЅРѕСЃС‚Рё",
                    "description": (
                        "РќРµРѕР±С‹РєРЅРѕРІРµРЅРЅРѕРµ С€РµСЃС‚РѕРµ С‡СѓРІСЃС‚РІРѕ, РїСЂРµРґСѓРїСЂРµР¶РґР°СЋС‰РµРµ "
                        "РџРёС‚РµСЂР° Рѕ РїСЂРёР±Р»РёР¶Р°СЋС‰РµР№СЃСЏ РѕРїР°СЃРЅРѕСЃС‚Рё."
                    )
                }
            }
        },
        {
            "key": "web-shooters",
            "icon": "web",
            "sort_order": 3,
            "translations": {
                "en": {
                    "label": "TECHNOLOGY",
                    "title": "Web-Shooters",
                    "value": "Mechanical web devices",
                    "description": (
                        "Invented wrist-mounted devices that allow Peter "
                        "to swing through the city and restrain enemies."
                    )
                },
                "ru": {
                    "label": "РўР•РҐРќРћР›РћР“РР",
                    "title": "РџР°СѓС‚РёРЅР°",
                    "value": "РњРµС…Р°РЅРёС‡РµСЃРєРёРµ РІРµР±-С€СѓС‚РµСЂС‹",
                    "description": (
                        "РР·РѕР±СЂРµС‚С‘РЅРЅС‹Рµ РџРёС‚РµСЂРѕРј СѓСЃС‚СЂРѕР№СЃС‚РІР° РЅР° Р·Р°РїСЏСЃС‚СЊСЏС…, "
                        "РїРѕР·РІРѕР»СЏСЋС‰РёРµ РІС‹РїСѓСЃРєР°С‚СЊ РїР°СѓС‚РёРЅСѓ, РїРµСЂРµРјРµС‰Р°С‚СЊСЃСЏ "
                        "РїРѕ РіРѕСЂРѕРґСѓ Рё РѕР±РµР·РґРІРёР¶РёРІР°С‚СЊ РїСЂРѕС‚РёРІРЅРёРєРѕРІ."
                    )
                }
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

        for language, values in data["translations"].items():
            set_translation(
                CharacterFactTranslation,
                {
                    "fact_id": fact.id,
                    "language_code": language
                },
                values
            )


def seed_universes(character):
    universes_data = [
        {
            "slug": "earth-616",
            "designation": "Earth-616",
            "translations": {
                "en": {
                    "name": "Earth-616",
                    "description": (
                        "The primary continuity of Marvel Comics."
                    )
                },
                "ru": {
                    "name": "Р—РµРјР»СЏ-616",
                    "description": (
                        "РћСЃРЅРѕРІРЅР°СЏ РІСЃРµР»РµРЅРЅР°СЏ РєРѕРјРёРєСЃРѕРІ Marvel."
                    )
                }
            }
        },
        {
            "slug": "mcu-earth-199999",
            "designation": "Earth-199999",
            "translations": {
                "en": {
                    "name": "Marvel Cinematic Universe",
                    "description": (
                        "The interconnected Marvel film universe."
                    )
                },
                "ru": {
                    "name": "РљРёРЅРµРјР°С‚РѕРіСЂР°С„РёС‡РµСЃРєР°СЏ РІСЃРµР»РµРЅРЅР°СЏ Marvel",
                    "description": (
                        "РћР±С‰Р°СЏ РІСЃРµР»РµРЅРЅР°СЏ С„РёР»СЊРјРѕРІ Marvel."
                    )
                }
            }
        },
        {
            "slug": "earth-1610",
            "designation": "Earth-1610",
            "translations": {
                "en": {
                    "name": "Ultimate Universe",
                    "description": (
                        "An alternate Marvel Comics continuity."
                    )
                },
                "ru": {
                    "name": "Р’СЃРµР»РµРЅРЅР°СЏ Ultimate",
                    "description": (
                        "РђР»СЊС‚РµСЂРЅР°С‚РёРІРЅР°СЏ РІСЃРµР»РµРЅРЅР°СЏ РєРѕРјРёРєСЃРѕРІ Marvel."
                    )
                }
            }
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

        for language, values in data["translations"].items():
            set_translation(
                UniverseTranslation,
                {
                    "universe_id": universe.id,
                    "language_code": language
                },
                values
            )

        universes.append(universe)

    character.universes = universes


def seed_comics(character):
    comics_data = [
        {
            "slug": "amazing-fantasy-15",
            "issue_number": 15,
            "publisher": "Marvel Comics",
            "publication_date": date(1962, 8, 1),
            "creators": "Stan Lee, Steve Ditko",
            "artists": "Steve Ditko",
            "cover_path": "/images/comics/amazing-fantasy-15.jpg",
            "titles": {
                "en": {
                    "title": "Amazing Fantasy #15",
                    "tag": "FIRST APPEARANCE",
                    "description": (
                        "The historic first appearance of Peter Parker "
                        "as Spider-Man and the introduction of the lesson "
                        "that great power comes with great responsibility."
                    )
                },
                "ru": {
                    "title": "Amazing Fantasy в„– 15",
                    "tag": "РџР•Р Р’РћР• РџРћРЇР’Р›Р•РќРР•",
                    "description": (
                        "РСЃС‚РѕСЂРёС‡РµСЃРєРёР№ РґРµР±СЋС‚ РџРёС‚РµСЂР° РџР°СЂРєРµСЂР° РІ РѕР±СЂР°Р·Рµ "
                        "Р§РµР»РѕРІРµРєР°-РїР°СѓРєР° Рё РїРµСЂРІРѕРµ РїРѕСЏРІР»РµРЅРёРµ Р·РЅР°РјРµРЅРёС‚РѕРіРѕ "
                        "РїСЂРёРЅС†РёРїР° РІРµР»РёРєРѕР№ РѕС‚РІРµС‚СЃС‚РІРµРЅРЅРѕСЃС‚Рё."
                    )
                }
            }
        },
        {
            "slug": "amazing-spider-man-1",
            "issue_number": 1,
            "publisher": "Marvel Comics",
            "publication_date": date(1963, 3, 1),
            "creators": "Stan Lee, Steve Ditko",
            "artists": "Steve Ditko",
            "cover_path": "/images/comics/amazing-spider-man-1.jpg",
            "titles": {
                "en": {
                    "title": "The Amazing Spider-Man #1",
                    "tag": "THE FIRST SERIES",
                    "description": (
                        "The first issue of Spider-Man's own ongoing series, "
                        "expanding the world of Peter Parker."
                    )
                },
                "ru": {
                    "title": "The Amazing Spider-Man в„– 1",
                    "tag": "РќРђР§РђР›Рћ РЎР•Р РР",
                    "description": (
                        "РџРµСЂРІС‹Р№ РІС‹РїСѓСЃРє СЃРѕР±СЃС‚РІРµРЅРЅРѕР№ СЂРµРіСѓР»СЏСЂРЅРѕР№ СЃРµСЂРёРё "
                        "Р§РµР»РѕРІРµРєР°-РїР°СѓРєР°, СЂР°СЃС€РёСЂРёРІС€РёР№ РјРёСЂ РџРёС‚РµСЂР° РџР°СЂРєРµСЂР°."
                    )
                }
            }
        },
        {
            "slug": "kravens-last-hunt",
            "issue_number": None,
            "publisher": "Marvel Comics",
            "publication_date": date(1987, 10, 1),
            "creators": "J. M. DeMatteis",
            "artists": "Mike Zeck",
            "cover_path": "/images/comics/kravens-last-hunt.jpg",
            "titles": {
                "en": {
                    "title": "Kraven's Last Hunt",
                    "tag": "CLASSIC STORYLINE",
                    "description": (
                        "A dark and influential Spider-Man storyline "
                        "exploring identity, obsession, and the limits "
                        "of a hero's endurance."
                    )
                },
                "ru": {
                    "title": "РџРѕСЃР»РµРґРЅСЏСЏ РѕС…РѕС‚Р° РљСЂСЌР№РІРµРЅР°",
                    "tag": "РљР›РђРЎРЎРР§Р•РЎРљРђРЇ РРЎРўРћР РРЇ",
                    "description": (
                        "РњСЂР°С‡РЅР°СЏ Рё Р·РЅР°С‡РёРјР°СЏ РёСЃС‚РѕСЂРёСЏ Рѕ Р§РµР»РѕРІРµРєРµ-РїР°СѓРєРµ, "
                        "Р·Р°С‚СЂР°РіРёРІР°СЋС‰Р°СЏ С‚РµРјС‹ Р»РёС‡РЅРѕСЃС‚Рё, РѕРґРµСЂР¶РёРјРѕСЃС‚Рё "
                        "Рё РїСЂРµРґРµР»РѕРІ С‡РµР»РѕРІРµС‡РµСЃРєРѕР№ СЃС‚РѕР№РєРѕСЃС‚Рё."
                    )
                }
            }
        },
        {
            "slug": "ultimate-spider-man-1",
            "issue_number": 1,
            "publisher": "Marvel Comics",
            "publication_date": date(2000, 9, 1),
            "creators": "Brian Michael Bendis",
            "artists": "Mark Bagley",
            "cover_path": "/images/comics/ultimate-spider-man-1.jpg",
            "titles": {
                "en": {
                    "title": "Ultimate Spider-Man #1",
                    "tag": "ALTERNATE UNIVERSE",
                    "description": (
                        "A modern retelling of Peter Parker's origin "
                        "in the Ultimate Marvel universe."
                    )
                },
                "ru": {
                    "title": "Ultimate Spider-Man в„– 1",
                    "tag": "РђР›Р¬РўР•Р РќРђРўРР’РќРђРЇ Р’РЎР•Р›Р•РќРќРђРЇ",
                    "description": (
                        "РЎРѕРІСЂРµРјРµРЅРЅРѕРµ РїРµСЂРµРѕСЃРјС‹СЃР»РµРЅРёРµ РёСЃС‚РѕСЂРёРё РїСЂРѕРёСЃС…РѕР¶РґРµРЅРёСЏ "
                        "РџРёС‚РµСЂР° РџР°СЂРєРµСЂР° РІРѕ РІСЃРµР»РµРЅРЅРѕР№ Ultimate Marvel."
                    )
                }
            }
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

        for language, values in data["titles"].items():
            set_translation(
                ComicTranslation,
                {
                    "comic_id": comic.id,
                    "language_code": language
                },
                values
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

    print("Spider-Man seed completed successfully.")
    print(f"Character: {character.slug}")
    print(f"Model: {character.model_path}")
    print(f"Sections: {len(sections)}")
    print(f"Comics: {len(character.comics)}")
    print(f"Universes: {len(character.universes)}")


if __name__ == "__main__":
    app = create_app()

    with app.app_context():
        seed()
