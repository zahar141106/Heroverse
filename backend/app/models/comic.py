from app.extensions import db

class Comic(db.Model):
    __tablename__ = "comics"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(150), unique=True, nullable=False, index=True)
    issue_number = db.Column(db.Integer)
    publisher = db.Column(db.String(100))
    publication_date = db.Column(db.Date)
    cover_path = db.Column(db.String(255))
    external_url = db.Column(db.String(500))
    creators = db.Column(db.String(500))
    artists = db.Column(db.String(500))

    translations = db.relationship(
        "ComicTranslation",
        back_populates="comic",
        cascade="all, delete-orphan"
    )

    characters = db.relationship(
        "Character",
        secondary="character_comics",
        back_populates="comics"
    )


class ComicTranslation(db.Model):
    __tablename__ = "comic_translations"
    __table_args__ = (
        db.UniqueConstraint("comic_id", "language_code"),
    )

    id = db.Column(db.Integer, primary_key=True)
    comic_id = db.Column(
        db.Integer,
        db.ForeignKey("comics.id"),
        nullable=False
    )
    language_code = db.Column(db.String(5), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    tag = db.Column(db.String(100))

    comic = db.relationship(
        "Comic",
        back_populates="translations"
    )
