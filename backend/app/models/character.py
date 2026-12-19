from app.extensions import db

character_comics = db.Table(
    "character_comics",
    db.Column("character_id", db.Integer, db.ForeignKey("characters.id"), primary_key=True),
    db.Column("comic_id", db.Integer, db.ForeignKey("comics.id"), primary_key=True)
)

character_universes = db.Table(
    "character_universes",
    db.Column("character_id", db.Integer, db.ForeignKey("characters.id"), primary_key=True),
    db.Column("universe_id", db.Integer, db.ForeignKey("universes.id"), primary_key=True)
)


class Character(db.Model):
    __tablename__ = "characters"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(150), unique=True, nullable=False, index=True)
    image_path = db.Column(db.String(255))
    model_path = db.Column(db.String(255))

    page_template = db.Column(
        db.String(50),
        nullable=False,
        default="generic",
        server_default="legacy"
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="draft",
        server_default="published"
    )

    theme_config = db.Column(
        db.JSON,
        nullable=False,
        default=dict,
        server_default=db.text("'{}'")
    )

    translations = db.relationship(
        "CharacterTranslation",
        back_populates="character",
        cascade="all, delete-orphan"
    )

    sections = db.relationship(
        "CharacterSection",
        back_populates="character",
        cascade="all, delete-orphan",
        order_by="CharacterSection.sort_order"
    )

    comics = db.relationship(
        "Comic",
        secondary=character_comics,
        back_populates="characters"
    )

    universes = db.relationship(
        "Universe",
        secondary=character_universes,
        back_populates="characters"
    )


class CharacterTranslation(db.Model):
    __tablename__ = "character_translations"
    __table_args__ = (
        db.UniqueConstraint("character_id", "language_code"),
    )

    id = db.Column(db.Integer, primary_key=True)
    character_id = db.Column(
        db.Integer,
        db.ForeignKey("characters.id"),
        nullable=False
    )
    language_code = db.Column(db.String(5), nullable=False, index=True)
    name = db.Column(db.String(150), nullable=False)
    alias = db.Column(db.String(150))
    biography = db.Column(db.Text)
    tagline = db.Column(db.String(255))

    character = db.relationship(
        "Character",
        back_populates="translations"
    )


class CharacterSection(db.Model):
    __tablename__ = "character_sections"
    __table_args__ = (
        db.UniqueConstraint("character_id", "section_key"),
    )

    id = db.Column(db.Integer, primary_key=True)
    character_id = db.Column(
        db.Integer,
        db.ForeignKey("characters.id"),
        nullable=False
    )
    section_key = db.Column(db.String(100), nullable=False)
    visual_key = db.Column(db.String(100))
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    display_date = db.Column(db.String(100))

    character = db.relationship(
        "Character",
        back_populates="sections"
    )

    translations = db.relationship(
        "CharacterSectionTranslation",
        back_populates="section",
        cascade="all, delete-orphan"
    )

    facts = db.relationship(
        "CharacterFact",
        back_populates="section",
        cascade="all, delete-orphan",
        order_by="CharacterFact.sort_order"
    )


class CharacterSectionTranslation(db.Model):
    __tablename__ = "character_section_translations"
    __table_args__ = (
        db.UniqueConstraint("section_id", "language_code"),
    )

    id = db.Column(db.Integer, primary_key=True)
    section_id = db.Column(
        db.Integer,
        db.ForeignKey("character_sections.id"),
        nullable=False
    )
    language_code = db.Column(db.String(5), nullable=False, index=True)
    eyebrow = db.Column(db.String(150))
    title = db.Column(db.String(200))
    subtitle = db.Column(db.String(255))
    body = db.Column(db.Text)
    secondary_body = db.Column(db.Text)
    reference_title = db.Column(db.String(200))
    reference_detail = db.Column(db.String(255))

    section = db.relationship(
        "CharacterSection",
        back_populates="translations"
    )


class CharacterFact(db.Model):
    __tablename__ = "character_facts"
    __table_args__ = (
        db.UniqueConstraint("section_id", "fact_key"),
    )

    id = db.Column(db.Integer, primary_key=True)
    section_id = db.Column(
        db.Integer,
        db.ForeignKey("character_sections.id"),
        nullable=False
    )
    fact_key = db.Column(db.String(100), nullable=False)
    icon_key = db.Column(db.String(100))
    sort_order = db.Column(db.Integer, nullable=False, default=0)

    section = db.relationship(
        "CharacterSection",
        back_populates="facts"
    )

    translations = db.relationship(
        "CharacterFactTranslation",
        back_populates="fact",
        cascade="all, delete-orphan"
    )


class CharacterFactTranslation(db.Model):
    __tablename__ = "character_fact_translations"
    __table_args__ = (
        db.UniqueConstraint("fact_id", "language_code"),
    )

    id = db.Column(db.Integer, primary_key=True)
    fact_id = db.Column(
        db.Integer,
        db.ForeignKey("character_facts.id"),
        nullable=False
    )
    language_code = db.Column(db.String(5), nullable=False, index=True)
    label = db.Column(db.String(150))
    title = db.Column(db.String(200))
    value = db.Column(db.String(255))
    description = db.Column(db.Text)

    fact = db.relationship(
        "CharacterFact",
        back_populates="translations"
    )
