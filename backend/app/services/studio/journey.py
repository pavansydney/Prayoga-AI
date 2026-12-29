"""The concept journey: the same idea across textbook and everyday settings."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.engines.semantics import eligible
from app.models import ChallengeRound, GeneratedChallenge, StudentProfile
from app.schemas.studio import Journey, JourneyStep
from app.services.presenter import concept_for
from app.services.studio.passport import outcome


def journey(db: Session, profile: StudentProfile, concept_id: str, current_context: str | None = None) -> Journey:
    # Scope method badges to the exact question. The passport separately groups by first setting.
    rounds = {}
    for record in db.scalars(select(ChallengeRound).where(
        ChallengeRound.profile_id == profile.id, ChallengeRound.concept_id == concept_id
    ).order_by(ChallengeRound.created_at, ChallengeRound.id)):
        rounds[record.challenge_id] = record
    steps = []
    topic = concept_for(concept_id).name.get(profile.language)
    for row in db.scalars(select(GeneratedChallenge).where(
        GeneratedChallenge.profile_id == profile.id, GeneratedChallenge.concept_id == concept_id
    ).order_by(GeneratedChallenge.created_at, GeneratedChallenge.id)):
        if not eligible(row):
            continue
        wording = row.narratives.get(profile.language, {})
        topic = wording.get("topic", topic)
        record = rounds.get(row.id)
        method = outcome(record) if record else None
        steps.append(JourneyStep(
            challenge_id=row.id, context=row.context_key,
            title=wording.get("setting", row.context_key.replace("-", " ").title()),
            status="new" if not record else "solved" if record.solved_at else "tried",
            current=row.id == current_context,
            method="assisted" if method in ("retry", "revealed") else method,
        ))
    return Journey(concept_id=concept_id, concept=topic, steps=steps)
