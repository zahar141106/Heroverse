
from datetime import datetime, timezone

from app.extensions import db


class FavoriteCharacter(db.Model):
    __tablename__ = "favorite_characters"
    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "character_id",
            name="uq_favorite_character_user_character"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    character_id = db.Column(
        db.Integer,
        db.ForeignKey("characters.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )


class FavoriteComic(db.Model):
    __tablename__ = "favorite_comics"
    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "comic_id",
            name="uq_favorite_comic_user_comic"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    comic_id = db.Column(
        db.Integer,
        db.ForeignKey("comics.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )


class ComicPage(db.Model):
    __tablename__ = "comic_pages"
    __table_args__ = (
        db.UniqueConstraint(
            "comic_id",
            "page_number",
            name="uq_comic_page_number"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    comic_id = db.Column(
        db.Integer,
        db.ForeignKey("comics.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    page_number = db.Column(db.Integer, nullable=False)
    image_path = db.Column(db.String(500), nullable=False)


class ReadingProgress(db.Model):
    __tablename__ = "reading_progress"
    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "comic_id",
            name="uq_reading_progress_user_comic"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    comic_id = db.Column(
        db.Integer,
        db.ForeignKey("comics.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    current_page_number = db.Column(
        db.Integer,
        nullable=False,
        default=1
    )
    is_completed = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
