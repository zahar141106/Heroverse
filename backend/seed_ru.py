from app import create_app
from app.extensions import db
from app.models import (
    Character,
    CharacterTranslation,
    CharacterSectionTranslation,
    CharacterFactTranslation,
    ComicTranslation,
    UniverseTranslation
)


def update_translation(model, filters, values):
    translation = model.query.filter_by(**filters).first()

    if translation is None:
        translation = model(**filters)

    for key, value in values.items():
        setattr(translation, key, value)

    db.session.add(translation)


def seed_russian():
    character = Character.query.filter_by(slug="tony-stark").first()

    if character is None:
        raise ValueError("Tony Stark character was not found")

    update_translation(
        CharacterTranslation,
        {
            "character_id": character.id,
            "language_code": "ru"
        },
        {
            "name": "Тони Старк",
            "alias": "Железный человек",
            "tagline": "Гений. Миллиардер. Плейбой. Филантроп.",
            "biography": (
                "Энтони Эдвард Старк - выдающийся изобретатель, инженер "
                "и промышленник. Создав свой первый бронированный костюм, "
                "он превратился из производителя оружия в одного из "
                "самых влиятельных защитников Земли. Будучи Железным "
                "человеком, Старк объединяет невероятный интеллект, "
                "передовые технологии и непоколебимую решимость "
                "защищать человечество."
            )
        }
    )

    section_translations = {
        "origin": {
            "eyebrow": "РОЖДЕНИЕ ЛЕГЕНДЫ",
            "title": "ПЕРВОЕ ПОЯВЛЕНИЕ",
            "subtitle": "Начало истории Железного человека.",
            "body": (
                "Тони Старк впервые появился в комиксе Tales of Suspense "
                "№ 39. Так началась история нового типа супергероя, "
                "главным оружием которого стал его собственный разум."
            ),
            "secondary_body": (
                "Созданный Стэном Ли, Ларри Либером, Доном Хеком "
                "и Джеком Кирби, Железный человек стал одним из самых "
                "узнаваемых персонажей Marvel."
            ),
            "reference_title": "TALES OF SUSPENSE",
            "reference_detail": "№ 39 · МАРТ 1963"
        },
        "identity": {
            "eyebrow": "ЗА БРОНЁЙ",
            "title": "ЧЕЛОВЕК. МАШИНА.",
            "subtitle": "Что делает Железного человека героем.",
            "body": (
                "Броня - лишь продолжение человека, который находится "
                "внутри неё. Главные сильные стороны Тони Старка — "
                "его интеллект, творческое мышление и способность "
                "превращать невозможные идеи в реальность."
            ),
            "secondary_body": None,
            "reference_title": None,
            "reference_detail": None
        },
        "multiverse": {
            "eyebrow": "ЗА ПРЕДЕЛАМИ ОДНОЙ РЕАЛЬНОСТИ",
            "title": "СКВОЗЬ МУЛЬТИВСЕЛЕННУЮ",
            "subtitle": "Разные миры. Разные судьбы.",
            "body": (
                "Тони Старк существует в нескольких реальностях. "
                "Каждая из них предлагает собственную интерпретацию "
                "человека, скрывающегося за бронёй."
            ),
            "secondary_body": None,
            "reference_title": None,
            "reference_detail": None
        },
        "legacy": {
            "eyebrow": "НАСЛЕДИЕ ГЕРОЯ",
            "title": "ЧАСТЬ ЧЕГО-ТО БОЛЬШЕГО",
            "subtitle": "Наследие одного из Мстителей.",
            "body": (
                "Путь Тони Старка изменил вселенную Marvel. От человека, "
                "создававшего оружие, до героя, отдавшего всё ради "
                "защиты других, — его история стала важнейшей главой "
                "в летописи Мстителей."
            ),
            "secondary_body": (
                "Финальная глава его истории в фильме «Мстители: "
                "Финал» стала одним из самых значимых моментов "
                "кинематографической вселенной Marvel."
            ),
            "reference_title": "МСТИТЕЛИ: ФИНАЛ",
            "reference_detail": "АПРЕЛЬ 2019"
        },
        "comics": {
            "eyebrow": "АРХИВ",
            "title": "КЛЮЧЕВЫЕ ИСТОРИИ",
            "subtitle": "Комиксы, определившие Железного человека.",
            "body": (
                "Познакомьтесь с наиболее значимыми историями "
                "Тони Старка - от его первого появления до "
                "важнейших глав его наследия."
            ),
            "secondary_body": None,
            "reference_title": None,
            "reference_detail": None
        }
    }

    for section in character.sections:
        values = section_translations.get(section.section_key)

        if values:
            update_translation(
                CharacterSectionTranslation,
                {
                    "section_id": section.id,
                    "language_code": "ru"
                },
                values
            )

    fact_translations = {
        "genius": {
            "label": "ИНТЕЛЛЕКТ",
            "title": "Гений",
            "value": "Гениальный интеллект",
            "description": (
                "Необыкновенный разум, способный создавать инженерные "
                "решения, меняющие представление о современных технологиях."
            )
        },
        "arc-reactor": {
            "label": "ЭНЕРГИЯ",
            "title": "Дуговой мини-реактор",
            "value": "Чистая энергия",
            "description": (
                "Революционный источник энергии, питающий броню "
                "и поддерживающий жизнь самого Тони."
            )
        },
        "stark-industries": {
            "label": "НАСЛЕДИЕ",
            "title": "Старк индастриас",
            "value": "Технологическая империя",
            "description": (
                "Промышленная основа технологического влияния "
                "Тони Старка и его изобретений."
            )
        }
    }

    for section in character.sections:
        for fact in section.facts:
            values = fact_translations.get(fact.fact_key)

            if values:
                update_translation(
                    CharacterFactTranslation,
                    {
                        "fact_id": fact.id,
                        "language_code": "ru"
                    },
                    values
                )

    universe_translations = {
        "earth-616": {
            "name": "Земля-616",
            "description": (
                "Основная непрерывность комиксов Marvel "
                "и главная вселенная истории Тони Старка."
            )
        },
        "mcu-earth-199999": {
            "name": "Кинематографическая вселенная Marvel",
            "description": (
                "Кинематографическая реальность, традиционно "
                "обозначаемая как Земля-199999 в материалах "
                "о мультивселенной Marvel. В самой MCU также "
                "используется обозначение Земля-616."
            )
        },
        "earth-1610": {
            "name": "Абсолютная вселенная",
            "description": (
                "Альтернативная вселенная Marvel с другой "
                "интерпретацией Тони Старка и брони Железного человека."
            )
        }
    }

    for universe in character.universes:
        values = universe_translations.get(universe.slug)

        if values:
            update_translation(
                UniverseTranslation,
                {
                    "universe_id": universe.id,
                    "language_code": "ru"
                },
                values
            )

    comic_translations = {
        "tales-of-suspense-39": {
            "title": "Tales of Suspense № 39",
            "tag": "ПЕРВОЕ ПОЯВЛЕНИЕ",
            "description": (
                "Исторический дебют Тони Старка и оригинального "
                "Железного человека, представивший одного из "
                "самых знаковых героев Marvel."
            )
        },
        "demon-in-a-bottle": {
            "title": "Демон в бутылке",
            "tag": "ИСТОРИЯ, ОПРЕДЕЛИВШАЯ ГЕРОЯ",
            "description": (
                "Знаковая история о борьбе Тони Старка "
                "с алкогольной зависимостью и личной цене "
                "жизни Железного человека."
            )
        },
        "extremis": {
            "title": "Экстремис",
            "tag": "СОВРЕМЕННАЯ КЛАССИКА",
            "description": (
                "Одна из важнейших современных историй "
                "Железного человека, переосмысливающая "
                "отношения Тони Старка с его бронёй."
            )
        },
        "civil-war-ii": {
            "title": "Гражданская война II",
            "tag": "СОБЫТИЕ MARVEL",
            "description": (
                "Масштабное событие Marvel, в центре которого "
                "оказывается Тони Старк и конфликт вокруг "
                "предсказания будущего, ответственности "
                "и вмешательства супергероев."
            )
        }
    }

    for comic in character.comics:
        values = comic_translations.get(comic.slug)

        if values:
            update_translation(
                ComicTranslation,
                {
                    "comic_id": comic.id,
                    "language_code": "ru"
                },
                values
            )

    db.session.commit()

    print("Russian translations completed successfully.")
    print(f"Character: {character.slug}")
    print(f"Sections: {len(section_translations)}")
    print(f"Comics: {len(comic_translations)}")
    print(f"Universes: {len(universe_translations)}")


if __name__ == "__main__":
    app = create_app()

    with app.app_context():
        seed_russian()
