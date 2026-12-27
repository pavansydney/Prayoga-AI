"""The concept journey: the same idea across textbook and everyday settings."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.content.catalog import CONCEPT_BY_ID
from app.engines.scoring import latest_evidence
from app.models import ChallengeRound, GeneratedChallenge, StudentProfile
from app.schemas.studio import Journey, JourneyStep
from app.services.learning import round_records
from app.services.studio.generator import concept_of, context_rank, eligible

LABEL_ORDER = ("school", "cricket", "shopping", "mobile", "travel", "cooking", "household", "environment")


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

    scenes = sorted((s for s in eligible(profile.grade) if concept_of(s) == concept_id), key=context_rank)
    by_context = {}
    for scene in scenes:
        by_context.setdefault(scene.context, scene)
    ordered = sorted(by_context.values(), key=lambda s: LABEL_ORDER.index(s.context))
    steps = [
        JourneyStep(
            context=s.context,
            title=s.title.get(profile.language),
            status=status.get(s.context, "new"),
            current=s.context == current_context,
            method=methods.get(s.context),
        )
        for s in ordered
    ]
    return Journey(concept_id=concept_id, concept=CONCEPT_BY_ID[concept_id].name.get(profile.language), steps=steps)
