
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
            "name": "Питер Паркер",
            "alias": "Человек-паук",
            "tagline": "Дружелюбный сосед. Необыкновенный герой.",
            "biography": (
                "Питер Паркер — талантливый молодой фотограф и учёный, "
                "получивший необыкновенные способности после укуса "
                "радиоактивного паука. Усвоив, что с великой силой "
                "приходит и великая ответственность, он стал Человеком-пауком "
                "и начал защищать Нью-Йорк, совмещая жизнь супергероя "
                "с обычными повседневными заботами."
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
                    "reference_detail": "#15 · AUGUST 1962"
                },
                "ru": {
                    "eyebrow": "РОЖДЕНИЕ ГЕРОЯ",
                    "title": "ПЕРВОЕ ПОЯВЛЕНИЕ",
                    "subtitle": "Начало истории Человека-паука.",
                    "body": (
                        "Питер Паркер впервые появился в комиксе Amazing Fantasy "
                        "№ 15 в августе 1962 года. Обычный подросток получил "
                        "необыкновенные способности и усвоил урок, определивший "
                        "всю его дальнейшую жизнь."
                    ),
                    "secondary_body": (
                        "Созданный Стэном Ли и Стивом Дитко, Человек-паук "
                        "стал одним из самых узнаваемых супергероев "
                        "в истории комиксов."
                    ),
                    "reference_title": "AMAZING FANTASY",
                    "reference_detail": "№ 15 · АВГУСТ 1962"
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
                    "eyebrow": "ЗА МАСКОЙ",
                    "title": "ПАРЕНЬ. ГЕРОЙ.",
                    "subtitle": "Что делает Человека-паука особенным.",
                    "body": (
                        "За маской скрывается Питер Паркер: пытливый ум, "
                        "обострённое чувство ответственности и человек, "
                        "который продолжает стараться поступать правильно, "
                        "несмотря на любые трудности."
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
                    "eyebrow": "ЗА ПРЕДЕЛАМИ ОДНОГО МИРА",
                    "title": "СКВОЗЬ ПАУЧЬЮ ВСЕЛЕННУЮ",
                    "subtitle": "Разные миры. Разные Люди-пауки.",
                    "body": (
                        "История Питера Паркера получила множество "
                        "интерпретаций в разных реальностях. От классических "
                        "комиксов до киноадаптаций — каждая вселенная "
                        "по-своему раскрывает образ дружелюбного соседа."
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
                    "eyebrow": "НАСЛЕДИЕ ГЕРОЯ",
                    "title": "С ВЕЛИКОЙ СИЛОЙ",
                    "subtitle": "Герой за маской.",
                    "body": (
                        "Наследие Человека-паука основано на смелости, "
                        "самопожертвовании и вере в то, что каждый способен "
                        "изменить мир к лучшему. Несмотря на потери и "
                        "невозможные испытания, Питер Паркер всегда "
                        "находит силы продолжать борьбу."
                    ),
                    "secondary_body": (
                        "Его история вдохновляет поколения читателей "
                        "и сделала Человека-паука одним из самых "
                        "значимых героев Marvel."
                    ),
                    "reference_title": "НАСЛЕДИЕ ЧЕЛОВЕКА-ПАУКА",
                    "reference_detail": "С 1962 ГОДА"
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
                    "eyebrow": "АРХИВ",
                    "title": "КЛЮЧЕВЫЕ ИСТОРИИ",
                    "subtitle": "Комиксы, определившие Человека-паука.",
                    "body": (
                        "Познакомьтесь с комиксами, которые сформировали "
                        "историю Питера Паркера: от его первого появления "
                        "до самых значимых глав приключений Человека-паука."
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
                    "label": "СПОСОБНОСТИ",
                    "title": "Физиология паука",
                    "value": "Сила и ловкость",
                    "description": (
                        "Сверхчеловеческая сила, скорость, реакция "
                        "и координация, полученные после укуса паука."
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
                    "label": "ИНСТИНКТ",
                    "title": "Паучье чутьё",
                    "value": "Чувство опасности",
                    "description": (
                        "Необыкновенное шестое чувство, предупреждающее "
                        "Питера о приближающейся опасности."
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
                    "label": "ТЕХНОЛОГИИ",
                    "title": "Паутина",
                    "value": "Механические веб-шутеры",
                    "description": (
                        "Изобретённые Питером устройства на запястьях, "
                        "позволяющие выпускать паутину, перемещаться "
                        "по городу и обездвиживать противников."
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
                    "name": "Земля-616",
                    "description": (
                        "Основная вселенная комиксов Marvel."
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
                    "name": "Кинематографическая вселенная Marvel",
                    "description": (
                        "Общая вселенная фильмов Marvel."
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
                    "name": "Вселенная Ultimate",
                    "description": (
                        "Альтернативная вселенная комиксов Marvel."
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
                    "title": "Amazing Fantasy № 15",
                    "tag": "ПЕРВОЕ ПОЯВЛЕНИЕ",
                    "description": (
                        "Исторический дебют Питера Паркера в образе "
                        "Человека-паука и первое появление знаменитого "
                        "принципа великой ответственности."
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
                    "title": "The Amazing Spider-Man № 1",
                    "tag": "НАЧАЛО СЕРИИ",
                    "description": (
                        "Первый выпуск собственной регулярной серии "
                        "Человека-паука, расширивший мир Питера Паркера."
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
                    "title": "Последняя охота Крэйвена",
                    "tag": "КЛАССИЧЕСКАЯ ИСТОРИЯ",
                    "description": (
                        "Мрачная и значимая история о Человеке-пауке, "
                        "затрагивающая темы личности, одержимости "
                        "и пределов человеческой стойкости."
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
                    "title": "Ultimate Spider-Man № 1",
                    "tag": "АЛЬТЕРНАТИВНАЯ ВСЕЛЕННАЯ",
                    "description": (
                        "Современное переосмысление истории происхождения "
                        "Питера Паркера во вселенной Ultimate Marvel."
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
