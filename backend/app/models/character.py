from app.extensions import db

character_comics = db.Table(
    "character_comics",
    db.Column("character_id", db.Integer, db.ForeignKey("characters.id"), primary_key=True),
    db.Column("comic_id", db.Integer, db.ForeignKey("comics.id"), primary_key=True)
)


class Character(db.Model):
    __tablename__ = "characters"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    alias = db.Column(db.String(150))
    biography = db.Column(db.Text)
    image_path = db.Column(db.String(255))
    model_path = db.Column(db.String(255))
    universe_id = db.Column(db.Integer, db.ForeignKey("universes.id"), nullable=False)

    universe = db.relationship("Universe", back_populates="characters")
    comics = db.relationship(
        "Comic",
        secondary=character_comics,
        back_populates="characters"
    )
