
from datetime import datetime
from pathlib import Path
import shutil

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


def create_database_backup():
    database_path = Path(db.engine.url.database)

    if not database_path.is_absolute():
        database_path = Path.cwd() / database_path

    if not database_path.exists():
        raise FileNotFoundError(
            f"Database file not found: {database_path}"
        )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = database_path.with_name(
        f"{database_path.stem}_before_spider_man_ru_{timestamp}{database_path.suffix}"
    )

    shutil.copy2(database_path, backup_path)
    print(f"Database backup created: {backup_path}")


def update_translation(model, filters, values):
    translation = model.query.filter_by(**filters).first()

    if translation is None:
        translation = model(**filters)

    for key, value in values.items():
        setattr(translation, key, value)

    db.session.add(translation)


def get_required(model, filters, label):
    item = model.query.filter_by(**filters).first()

    if item is None:
        raise RuntimeError(f"Required record not found: {label}")

    return item


def seed_character(character):
    update_translation(
        CharacterTranslation,
        {
            "character_id": character.id,
            "language_code": "ru"
        },
        {
            "name": "Питер Паркер",
            "alias": "Человек-паук",
            "tagline": "Дружелюбный сосед. Необыкновенный герой.",
            "biography": (
                "Питер Паркер — талантливый молодой фотограф и учёный, "
                "получивший необычайные способности после укуса радиоактивного "
                "паука. Усвоив, что с великой силой приходит и великая "
                "ответственность, он стал Человеком-пауком и начал защищать "
                "Нью-Йорк, стараясь при этом сохранить обычную жизнь."
            )
        }
    )


def seed_sections(character):
    sections_data = {
        "origin": {
            "eyebrow": "РОЖДЕНИЕ ГЕРОЯ",
            "title": "ПЕРВОЕ ПОЯВЛЕНИЕ",
            "subtitle": "Начало истории Человека-паука.",
            "body": (
                "Питер Паркер впервые появился в комиксе Amazing Fantasy №15 "
                "в августе 1962 года. Обычный подросток получил невероятные "
                "способности и усвоил урок, который определил всю его дальнейшую жизнь."
            ),
            "secondary_body": (
                "Созданный Стэном Ли и Стивом Дитко, Человек-паук стал одним "
                "из самых узнаваемых супергероев в истории комиксов."
            ),
            "reference_title": "AMAZING FANTASY",
            "reference_detail": "№15 · АВГУСТ 1962"
        },
        "identity": {
            "eyebrow": "ЗА МАСКОЙ",
            "title": "ПОДРОСТОК. ГЕРОЙ.",
            "subtitle": "Что делает Человека-паука особенным.",
            "body": (
                "За маской скрывается Питер Паркер: любознательный ум, "
                "обострённое чувство ответственности и молодой человек, "
                "который никогда не перестаёт стараться поступать правильно, "
                "несмотря на любые трудности."
            ),
            "secondary_body": None,
            "reference_title": None,
            "reference_detail": None
        },
        "multiverse": {
            "eyebrow": "ЗА ПРЕДЕЛАМИ ОДНОГО МИРА",
            "title": "ПО ВСЕМУ ПАУЧЬЕМУ МУЛЬТИВЕРСУ",
            "subtitle": "Разные миры. Разные Люди-пауки.",
            "body": (
                "История Питера Паркера получила множество интерпретаций "
                "в разных реальностях. От классических комиксов до "
                "кинематографических воплощений — каждая вселенная "
                "по-своему раскрывает образ дружелюбного соседа."
            ),
            "secondary_body": None,
            "reference_title": None,
            "reference_detail": None
        },
        "legacy": {
            "eyebrow": "НАСЛЕДИЕ, КОТОРОЕ ЖИВЁТ",
            "title": "С ВЕЛИКОЙ ОТВЕТСТВЕННОСТЬЮ",
            "subtitle": "Герой, скрывающийся за маской.",
            "body": (
                "Наследие Человека-паука основано на смелости, самопожертвовании "
                "и вере в то, что каждый способен изменить мир к лучшему. "
                "Несмотря на личные потери и почти невозможные испытания, "
                "Питер Паркер всегда находит причину продолжать борьбу."
            ),
            "secondary_body": (
                "Его история вдохновила поколения читателей и сделала "
                "Человека-паука одним из самых знаковых и любимых героев Marvel."
            ),
            "reference_title": "НАСЛЕДИЕ ЧЕЛОВЕКА-ПАУКА",
            "reference_detail": "С 1962 ГОДА"
        },
        "comics": {
            "eyebrow": "АРХИВ",
            "title": "КЛЮЧЕВЫЕ ИСТОРИИ",
            "subtitle": "Комиксы, определившие Человека-паука.",
            "body": (
                "Откройте для себя комиксы, сформировавшие историю Питера "
                "Паркера: от его первого появления до наиболее влиятельных "
                "глав в истории Человека-паука."
            ),
            "secondary_body": None,
            "reference_title": None,
            "reference_detail": None
        }
    }

    for section_key, values in sections_data.items():
        section = get_required(
            CharacterSection,
            {
                "character_id": character.id,
                "section_key": section_key
            },
            f"section {section_key}"
        )

        update_translation(
            CharacterSectionTranslation,
            {
                "section_id": section.id,
                "language_code": "ru"
            },
            values
        )


def seed_facts(character):
    identity_section = get_required(
        CharacterSection,
        {
            "character_id": character.id,
            "section_key": "identity"
        },
        "identity section"
    )

    facts_data = {
        "spider-powers": {
            "label": "СПОСОБНОСТИ",
            "title": "Физиология паука",
            "value": "Сверхчеловеческая сила и ловкость",
            "description": (
                "Сверхчеловеческая сила, скорость, реакция и координация, "
                "полученные после укуса радиоактивного паука."
            )
        },
        "spider-sense": {
            "label": "ИНСТИНКТ",
            "title": "Паучье чутьё",
            "value": "Чувство опасности",
            "description": (
                "Необычайное шестое чувство, которое предупреждает Питера "
                "о приближающейся опасности."
            )
        },
        "web-shooters": {
            "label": "ТЕХНОЛОГИИ",
            "title": "Паутинные шутеры",
            "value": "Механические устройства для запуска паутины",
            "description": (
                "Изобретённые Питером устройства, закреплённые на запястьях. "
                "С их помощью он выпускает паутину, перемещается по городу "
                "и обездвиживает противников."
            )
        }
    }

    for fact_key, values in facts_data.items():
        fact = get_required(
            CharacterFact,
            {
                "section_id": identity_section.id,
                "fact_key": fact_key
            },
            f"fact {fact_key}"
        )

        update_translation(
            CharacterFactTranslation,
            {
                "fact_id": fact.id,
                "language_code": "ru"
            },
            values
        )


def seed_universes(character):
    universes_data = {
        "earth-616": {
            "name": "Земля-616",
            "description": (
                "Основная вселенная комиксов Marvel, в которой происходят "
                "классические истории о Человеке-пауке."
            )
        },
        "mcu-earth-199999": {
            "name": "Кинематографическая вселенная Marvel",
            "description": (
                "Общая вселенная фильмов Marvel, объединяющая истории "
                "различных супергероев."
            )
        },
        "earth-1610": {
            "name": "Вселенная Ultimate",
            "description": (
                "Альтернативная вселенная комиксов Marvel с переосмысленной "
                "историей Питера Паркера и других персонажей."
            )
        }
    }

    for slug, values in universes_data.items():
        universe = get_required(
            Universe,
            {"slug": slug},
            f"universe {slug}"
        )

        update_translation(
            UniverseTranslation,
            {
                "universe_id": universe.id,
                "language_code": "ru"
            },
            values
        )


def seed_comics(character):
    comics_data = {
        "amazing-fantasy-15": {
            "title": "Amazing Fantasy №15",
            "tag": "ПЕРВОЕ ПОЯВЛЕНИЕ",
            "description": (
                "Исторический дебют Питера Паркера в образе Человека-паука. "
                "Именно здесь впервые прозвучал принцип: с великой силой "
                "приходит и великая ответственность."
            )
        },
        "amazing-spider-man-1": {
            "title": "The Amazing Spider-Man №1",
            "tag": "НАЧАЛО СОБСТВЕННОЙ СЕРИИ",
            "description": (
                "Первый выпуск собственной регулярной серии Человека-паука, "
                "который расширил мир Питера Паркера и познакомил читателей "
                "с новыми сторонами его жизни."
            )
        },
        "kravens-last-hunt": {
            "title": "Последняя охота Крэйвена",
            "tag": "КЛАССИЧЕСКАЯ ИСТОРИЯ",
            "description": (
                "Мрачная и знаковая история о Человеке-пауке, затрагивающая "
                "темы личности, одержимости и пределов человеческой стойкости."
            )
        },
        "ultimate-spider-man-1": {
            "title": "Ultimate Spider-Man №1",
            "tag": "АЛЬТЕРНАТИВНАЯ ВСЕЛЕННАЯ",
            "description": (
                "Современное переосмысление истории происхождения Питера "
                "Паркера во вселенной Ultimate Marvel."
            )
        }
    }

    for slug, values in comics_data.items():
        comic = get_required(
            Comic,
            {"slug": slug},
            f"comic {slug}"
        )

        update_translation(
            ComicTranslation,
            {
                "comic_id": comic.id,
                "language_code": "ru"
            },
            values
        )


def seed():
    create_database_backup()

    character = get_required(
        Character,
        {"slug": "spider-man"},
        "Spider-Man character"
    )

    try:
        seed_character(character)
        seed_sections(character)
        seed_facts(character)
        seed_universes(character)
        seed_comics(character)

        db.session.commit()

        print()
        print("Spider-Man Russian translations updated successfully.")
        print("Updated character: spider-man")
        print("Updated sections: 5")
        print("Updated facts: 3")
        print("Updated universes: 3")
        print("Updated comics: 4")

    except Exception:
        db.session.rollback()
        raise


if __name__ == "__main__":
    app = create_app()

    with app.app_context():
        seed()
