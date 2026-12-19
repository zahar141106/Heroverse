
import argparse
import re
import shutil
from datetime import datetime
from pathlib import Path

from app import create_app
from app.extensions import db
from app.models import (
    CharacterTranslation,
    CharacterSectionTranslation,
    CharacterFactTranslation,
    ComicTranslation,
    UniverseTranslation,
)


TRANSLATION_MODELS = [
    CharacterTranslation,
    CharacterSectionTranslation,
    CharacterFactTranslation,
    ComicTranslation,
    UniverseTranslation,
]

MOJIBAKE_PATTERN = re.compile(
    r"Р[А-Яа-яЁё]|С[А-Яа-яЁё]|вЂ|в„|Ã.|Â."
)


def corruption_score(value):
    return len(MOJIBAKE_PATTERN.findall(value))


def repair_text(value):
    if not isinstance(value, str) or not value:
        return value

    current = value

    for _ in range(3):
        if corruption_score(current) == 0:
            break

        try:
            candidate = current.encode("cp1251").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            break

        if corruption_score(candidate) >= corruption_score(current):
            break

        current = candidate

    return current


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Save repairs to the database",
    )
    args = parser.parse_args()

    app = create_app()

    with app.app_context():
        changes = []

        for model in TRANSLATION_MODELS:
            records = model.query.filter_by(language_code="ru").all()

            for record in records:
                for column in model.__table__.columns:
                    field = column.name

                    if field in {"id", "language_code"}:
                        continue

                    old_value = getattr(record, field)

                    if not isinstance(old_value, str):
                        continue

                    new_value = repair_text(old_value)

                    if new_value != old_value:
                        changes.append(
                            (record, field, old_value, new_value)
                        )

        print(f"Found {len(changes)} possible repairs.\n")

        for record, field, old_value, new_value in changes:
            print(f"{record.__class__.__name__} | ID: {record.id} | {field}")
            print(f"  OLD: {old_value}")
            print(f"  NEW: {new_value}")
            print()

        if not changes:
            print("No changes required.")
            return

        if not args.apply:
            print("DRY RUN: database was not modified.")
            print("Check the proposed changes before applying them.")
            print("To save the changes, run:")
            print("python repair_russian_encoding.py --apply")
            return

        database_path = db.engine.url.database

        if not database_path or database_path == ":memory:":
            raise RuntimeError(
                "Could not determine the SQLite database file."
            )

        database_path = Path(database_path)

        if not database_path.is_absolute():
            database_path = Path(app.instance_path) / database_path

        database_path = database_path.resolve()

        if not database_path.exists():
            raise FileNotFoundError(
                f"Database file not found: {database_path}"
            )

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = database_path.with_name(
            f"{database_path.stem}_backup_{timestamp}"
            f"{database_path.suffix}"
        )

        db.session.flush()
        shutil.copy2(database_path, backup_path)

        try:
            for record, field, old_value, new_value in changes:
                setattr(record, field, new_value)

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        print("Repairs saved successfully.")
        print(f"Backup created: {backup_path}")
        print(f"Updated fields: {len(changes)}")


if __name__ == "__main__":
    main()
