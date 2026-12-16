from app.extensions import db

class Universe(db.Model):
    __tablename__ = "universes"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)

    characters = db.relationship(
        "Character",
        back_populates="universe",
        cascade="all, delete-orphan"
    )
