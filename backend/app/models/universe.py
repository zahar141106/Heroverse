from app.extensions import db

class Universe(db.Model):
    __tablename__ = "universes"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(150), unique=True, nullable=False, index=True)
    designation = db.Column(db.String(100))

    translations = db.relationship(
        "UniverseTranslation",
        back_populates="universe",
        cascade="all, delete-orphan"
    )

    characters = db.relationship(
        "Character",
        secondary="character_universes",
        back_populates="universes"
    )


class UniverseTranslation(db.Model):
    __tablename__ = "universe_translations"
    __table_args__ = (
        db.UniqueConstraint("universe_id", "language_code"),
    )

    id = db.Column(db.Integer, primary_key=True)
    universe_id = db.Column(
        db.Integer,
        db.ForeignKey("universes.id"),
        nullable=False
    )
    language_code = db.Column(db.String(5), nullable=False, index=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)

    universe = db.relationship(
        "Universe",
        back_populates="translations"
    )
