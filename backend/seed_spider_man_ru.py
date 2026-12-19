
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
    UniverseTranslation,
)


TRANSLATIONS = {
    "character": {
        "name": "Питер Паркер",
        "alias": "Человек-паук",
        "tagline": "С большой силой приходит большая ответственность.",
        "biography": (
            "Питер Паркер — талантливый молодой фотограф и учёный, "
            "получивший сверхчеловеческие способности после укуса "
            "радиоактивного паука. После трагической гибели дяди Бена "
            "Питер осознал, что обязан использовать свои способности "
            "для защиты невинных. Под маской Человека-паука он стал "
            "одним из величайших героев Нью-Йорка, совмещая борьбу "
            "с преступностью с обычной жизнью."
        ),
    },
    "sections": {
        "origin": {
            "eyebrow": "НАЧАЛО ИСТОРИИ",
            "title": "Рождение героя",
            "subtitle": "Укус, изменивший всю жизнь.",
            "body": (
                "Питер Паркер был обычным школьником, пока во время "
                "научной выставки его не укусил радиоактивный паук. "
                "В результате он получил невероятную силу, скорость, "
                "ловкость и способность цепляться за поверхности."
            ),
            "secondary_body": (
                "После смерти дяди Бена Питер понял, что сила "
                "обязывает его защищать других. Так появился "
                "Человек-паук."
            ),
            "reference_title": "Amazing Fantasy #15",
            "reference_detail": "Первое появление — август 1962 года",
        },
        "identity": {
            "eyebrow": "ЛИЧНОСТЬ",
            "title": "Человек за маской",
            "subtitle": "Герой, которому приходится жить обычной жизнью.",
            "body": (
                "Питер Паркер постоянно балансирует между личной "
                "жизнью и обязанностями супергероя. Учёба, работа, "
                "друзья и близкие нередко вступают в конфликт "
                "с его обязанностью защищать город."
            ),
            "secondary_body": (
                "Несмотря на трудности, Питер сохраняет чувство "
                "юмора, сострадание и верность своим принципам."
            ),
            "reference_title": "Питер Паркер",
            "reference_detail": "Настоящее имя Человека-паука",
        },
        "multiverse": {
            "eyebrow": "МУЛЬТИВСЕЛЕННАЯ",
            "title": "Множество судеб",
            "subtitle": "Один символ — бесконечное число историй.",
            "body": (
                "В разных вселенных существуют собственные версии "
                "Человека-паука. Некоторые из них отличаются возрастом, "
                "происхождением, окружением и обстоятельствами, "
                "но объединены общей идеей ответственности."
            ),
            "secondary_body": (
                "Истории мультивселенной показывают, что героем "
                "может стать любой человек, готовый поступать правильно."
            ),
            "reference_title": "Spider-Verse",
            "reference_detail": "Истории о пауках из разных миров",
        },
        "legacy": {
            "eyebrow": "НАСЛЕДИЕ",
            "title": "Символ надежды",
            "subtitle": "Дружелюбный сосед, который никогда не сдаётся.",
            "body": (
                "Человек-паук стал одним из самых узнаваемых "
                "супергероев Marvel. Его истории посвящены не только "
                "сражениям со злодеями, но и ответственности, "
                "потерям, дружбе и взрослению."
            ),
            "secondary_body": (
                "Его пример вдохновил множество других героев "
                "и доказал, что настоящая сила заключается "
                "не только в способностях, но и в выборе человека."
            ),
            "reference_title": "Наследие Человека-паука",
            "reference_detail": "Один из главных героев Marvel",
        },
        "comics": {
            "eyebrow": "ЧТО ПОЧИТАТЬ",
            "title": "Ключевые выпуски",
            "subtitle": "Истории, сформировавшие легенду.",
            "body": (
                "Путь Человека-паука раскрывается через десятилетия "
                "комиксов. От первого появления до психологически "
                "сложных историй о его главных испытаниях."
            ),
            "secondary_body": (
                "Эти выпуски позволяют проследить развитие "
                "персонажа и понять, почему он стал культовым."
            ),
            "reference_title": "Комиксы Marvel",
            "reference_detail": "Основные истории персонажа",
        },
    },
    "facts": {
        "spider-powers": {
            "label": "СПОСОБНОСТИ",
            "title": "Паучьи способности",
            "value": "Сверхчеловеческие",
            "description": (
                "Повышенные сила, скорость, ловкость, выносливость "
                "и способность цепляться за различные поверхности."
            ),
        },
        "spider-sense": {
            "label": "ЧУВСТВО",
            "title": "Паучье чутьё",
            "value": "Предупреждение об опасности",
            "description": (
                "Особое чувство позволяет Питеру заранее замечать "
                "угрозы и реагировать на них."
            ),
        },
        "web-shooters": {
            "label": "ТЕХНОЛОГИИ",
            "title": "Паутина",
            "value": "Механические веб-шутеры",
            "description": (
                "Созданные Питером устройства выпускают прочную "
                "искусственную паутину, которую он использует "
                "для передвижения и обездвиживания противников."
            ),
        },
    },
    "universes": {
        "earth-616": {
            "name": "Земля-616",
            "description": (
                "Основная вселенная комиксов Marvel, в которой "
                "разворачивается классическая история Питера Паркера."
            ),
        },
        "mcu-earth-199999": {
            "name": "Кинематографическая вселенная Marvel",
            "description": (
                "Вселенная фильмов Marvel Studios, в которой "
                "Человека-паука играет Том Холланд."
            ),
        },
        "earth-1610": {
            "name": "Земля-1610",
            "description": (
                "Вселенная Ultimate Marvel, известная своей "
                "современной интерпретацией истории Питера Паркера."
            ),
        },
    },
    "comics": {
        "amazing-fantasy-15": {
            "title": "Удивительная фантазия №15",
            "description": (
                "Дебют Человека-паука. История рассказывает о Питере "
                "Паркере, получившем паучьи способности и осознавшем "
                "цену безответственного поступка."
            ),
            "tag": "Первое появление",
        },
        "amazing-spider-man-1": {
            "title": "Удивительный Человек-паук №1",
            "description": (
                "Первый выпуск собственной серии Человека-паука. "
                "Питер начинает свой путь в качестве героя Нью-Йорка."
            ),
            "tag": "Начало серии",
        },
        "kravens-last-hunt": {
            "title": "Последняя охота Крэйвена",
            "description": (
                "Одна из самых мрачных историй о Человеке-пауке. "
                "Охотник Крэйвен пытается доказать своё превосходство "
                "над величайшим противником."
            ),
            "tag": "Культовая история",
        },
        "ultimate-spider-man-1": {
            "title": "Ultimate Человек-паук №1",
            "description": (
                "Современное переосмысление происхождения Питера "
                "Паркера и его превращения в Человека-паука."
            ),
            "tag": "Альтернативная вселенная",
        },
    },
}


def backup_database():
    database_path = db.engine.url.database

    if not database_path or database_path == ":memory:":
        raise RuntimeError("Не удалось определить путь к SQLite базе данных.")

    path = Path(database_path)

    if not path.is_absolute():
        path = Path.cwd() / path

    if not path.exists():
        raise FileNotFoundError(f"База данных не найдена: {path}")

    backup_path = path.with_name(
        f"{path.stem}_before_spiderman_ru_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}{path.suffix}"
    )

    shutil.copy2(path, backup_path)
    print(f"Резервная копия: {backup_path}")


def update_translation(model, filters, values, description):
    record = model.query.filter_by(**filters).first()

    if record is None:
        raise RuntimeError(f"Не найдена запись: {description}")

    for field, value in values.items():
        setattr(record, field, value)


def run():
    character = Character.query.filter_by(slug="spider-man").first()

    if character is None:
        raise RuntimeError("Персонаж spider-man не найден.")

    backup_database()

    try:
        update_translation(
            CharacterTranslation,
            {
                "character_id": character.id,
                "language_code": "ru",
            },
            TRANSLATIONS["character"],
            "Перевод персонажа",
        )

        for section_key, values in TRANSLATIONS["sections"].items():
            section = CharacterSection.query.filter_by(
                character_id=character.id,
                section_key=section_key,
            ).first()

            if section is None:
                raise RuntimeError(f"Не найдена секция: {section_key}")

            update_translation(
                CharacterSectionTranslation,
                {
                    "section_id": section.id,
                    "language_code": "ru",
                },
                values,
                f"Перевод секции {section_key}",
            )

        for fact_key, values in TRANSLATIONS["facts"].items():
            fact = (
                CharacterFact.query
                .join(CharacterSection)
                .filter(
                    CharacterSection.character_id == character.id,
                    CharacterFact.fact_key == fact_key,
                )
                .first()
            )

            if fact is None:
                raise RuntimeError(f"Не найден факт: {fact_key}")

            update_translation(
                CharacterFactTranslation,
                {
                    "fact_id": fact.id,
                    "language_code": "ru",
                },
                values,
                f"Перевод факта {fact_key}",
            )

        for slug, values in TRANSLATIONS["universes"].items():
            universe = Universe.query.filter_by(slug=slug).first()

            if universe is None or character not in universe.characters:
                raise RuntimeError(
                    f"Вселенная {slug} не связана с Spider-Man."
                )

            update_translation(
                UniverseTranslation,
                {
                    "universe_id": universe.id,
                    "language_code": "ru",
                },
                values,
                f"Перевод вселенной {slug}",
            )

        for slug, values in TRANSLATIONS["comics"].items():
            comic = Comic.query.filter_by(slug=slug).first()

            if comic is None or character not in comic.characters:
                raise RuntimeError(
                    f"Комикс {slug} не связан с Spider-Man."
                )

            update_translation(
                ComicTranslation,
                {
                    "comic_id": comic.id,
                    "language_code": "ru",
                },
                values,
                f"Перевод комикса {slug}",
            )

        db.session.commit()

        print("Русские переводы Spider-Man успешно обновлены.")
        print("Обновлены: персонаж, 5 секций, 3 факта, 3 вселенные, 4 комикса.")

    except Exception:
        db.session.rollback()
        raise


if __name__ == "__main__":
    app = create_app()

    with app.app_context():
        run()
