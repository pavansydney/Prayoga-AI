"""The concept journey: the same idea across textbook and everyday settings."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.engines.scoring import latest_evidence
from app.models import ChallengeRound, GeneratedChallenge, StudentProfile
from app.schemas.studio import Journey, JourneyStep
from app.services.learning import round_records
from app.services.presenter import concept_for


def journey(db: Session, profile: StudentProfile, concept_id: str, current_context: str | None = None) -> Journey:
    evidence = latest_evidence(r for r in round_records(db, profile.id) if r.concept_id == concept_id)
    methods = {
        r.context_key: "independent" if r.independent and r.reasoning_correct else
        "assisted" if r.first_assisted or not r.first_correct else "unchecked"
        for r in evidence if r.context_key
    }
    status: dict[str, str] = {}
    rows = db.execute(
        select(GeneratedChallenge.context_key, ChallengeRound.solved_at, ChallengeRound.attempts_count)
        .join(ChallengeRound, ChallengeRound.challenge_id == GeneratedChallenge.id)
        .where(GeneratedChallenge.profile_id == profile.id, GeneratedChallenge.concept_id == concept_id)
    )
    for context, solved_at, attempts in rows:
        if solved_at:
            status[context] = "solved"
        elif attempts and status.get(context) != "solved":
            status[context] = "tried"

    rows = db.scalars(select(GeneratedChallenge).where(
        GeneratedChallenge.profile_id == profile.id, GeneratedChallenge.concept_id == concept_id
    ).order_by(GeneratedChallenge.created_at, GeneratedChallenge.id))
    labels = {}
    topic = concept_for(concept_id).name.get(profile.language)
    for row in rows:
        wording = row.narratives.get(profile.language, {})
        topic = wording.get("topic", topic)
        labels[row.context_key] = wording.get("setting", row.context_key.replace("-", " ").title())
    steps = [
        JourneyStep(context=key, title=label, status=status.get(key, "new"),
                    current=key == current_context, method=methods.get(key))
        for key, label in labels.items()
    ]
    return Journey(concept_id=concept_id, concept=topic, steps=steps)
