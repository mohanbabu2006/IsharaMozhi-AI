"""Seed the database with vocabulary and all available model versions."""

from sqlalchemy import select

from app.models.tables import ModelVersion, SignCategory, SignVocabulary
from app.services.recognizer import get_engine


def seed(db):
    # Seed vocabulary using the main INCLUDE 262-sign model.
    include_engine = get_engine("include262")

    if not db.scalar(select(SignVocabulary.id).limit(1)):
        categories = {
            name: SignCategory(name=name)
            for name in sorted(set(include_engine.categories))
        }

        db.add_all(categories.values())
        db.flush()

        db.add_all(
            SignVocabulary(
                label=label,
                display_name=name,
                category_id=categories[category].id,
                has_reference=False,
            )
            for label, name, category in zip(
                include_engine.labels,
                include_engine.names,
                include_engine.categories,
            )
        )

    # Register both recognition models.
    model_origins = {
        "include262": (
            "Pretrained by github.com/aJoshiG/isl-recognition "
            "(MIT), trained on INCLUDE + Google ISLR"
        ),
        "greetings9": (
            "IsharaMozhi AI model trained on 9 ISL greeting signs"
        ),
    }

    for key, origin in model_origins.items():
        engine = get_engine(key)

        existing = db.scalar(
            select(ModelVersion.id).where(
                ModelVersion.sha256 == engine.sha256
            )
        )

        if not existing:
            db.add(
                ModelVersion(
                    key=key,
                    sha256=engine.sha256,
                    num_classes=len(engine.labels),
                    origin=origin,
                )
            )

    db.commit()
