from app.extensions import db

class Comic(db.Model):
    __tablename__ = "comics"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    issue_number = db.Column(db.Integer)
    description = db.Column(db.Text)
    cover_path = db.Column(db.String(255))
    external_url = db.Column(db.String(500))

    characters = db.relationship(
        "Character",
        secondary="character_comics",
        back_populates="comics"
    )
