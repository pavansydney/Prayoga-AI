from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.content.catalog import CHALLENGE_BY_ID, CONCEPT_BY_ID, OBJECT_BY_ID
from app.content.challenges import CHALLENGES
from app.content.concepts import CONCEPTS
from app.content.objects import OBJECTS
from app.content.schema import Challenge, DemoObject
from app.core.database import get_db
from app.core.security import current_profile
from app.models import SavedDiscovery, StudentProfile
from app.schemas import (
    AttemptInput,
    AttemptOut,
    ChallengeOut,
    ConceptOut,
    DemoObjectOut,
    FeedOut,
    HintOut,
    ReasoningInput,
    ReasoningResult,
    RevealOut,
    TextDiscoveryInput,
)
from app.services import challenges as challenge_store
from app.services import insights, learning, presenter

router = APIRouter(tags=["learning"])

SESSION_LENGTH = 5
CONTEXT_ORDER = ("academic", "familiar", "unfamiliar")
DIAGNOSTIC_IDS = ("unit-rates-a", "percentages-a", "pythagoras-a", "speed-time-a")


def _challenge(db: Session, profile: StudentProfile, challenge_id: str) -> Challenge:
    challenge, _ = challenge_store.find(db, profile.id, challenge_id)
    if challenge is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Challenge not found.")
    return challenge


def _next_challenge(db: Session, profile: StudentProfile, challenge: Challenge) -> str | None:
    """Move along textbook → familiar → unfamiliar, then on to a related concept."""
    done = {r.challenge_id for r in learning.round_records(db, profile.id)} | {challenge.id}

    def unseen(concept_id: str) -> list[Challenge]:
        return sorted(
            (
                c
                for c in CHALLENGES
                if c.concept_id == concept_id and c.id not in done and c.min_grade <= profile.grade
            ),
            key=lambda c: (CONTEXT_ORDER.index(c.context_type), c.difficulty),
        )

    step = CONTEXT_ORDER.index(challenge.context_type)
    later = [c for c in unseen(challenge.concept_id) if CONTEXT_ORDER.index(c.context_type) > step]
    candidates = later + unseen(challenge.concept_id)
    for related in presenter.concept_for(challenge.concept_id).related:
        candidates += unseen(related)
    return candidates[0].id if candidates else None


@router.get("/feed", response_model=FeedOut)
def feed(
    exclude: str = Query(default="", max_length=2000, description="Comma-separated challenge ids already seen"),
    concept: str | None = Query(default=None, max_length=64),
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
):
    """A short session of recommended challenges with a natural stopping point."""
    rounds = learning.round_records(db, profile.id)
    skipped = set(filter(None, exclude.split(",")))
    if concept:
        if concept not in CONCEPT_BY_ID:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Concept not found.")
        skipped |= {c.id for c in CHALLENGES if c.concept_id != concept}
    items = insights.recommended_views(db, profile, rounds, SESSION_LENGTH, skipped)
    return FeedOut(items=items, session_length=SESSION_LENGTH)


@router.get("/challenges/{challenge_id}", response_model=ChallengeOut)
def get_challenge(
    challenge_id: str,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
):
    _challenge(db, profile, challenge_id)
    return insights.view(db, profile, challenge_id, insights.saved_ids(db, profile.id))


@router.post("/challenges/{challenge_id}/attempt", response_model=AttemptOut)
def attempt(
    challenge_id: str,
    payload: AttemptInput,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
):
    challenge = _challenge(db, profile, challenge_id)
    record, result = learning.submit_attempt(
        db, profile.id, challenge, payload.answer, payload.unit, payload.source
    )
    language = profile.language
    pending = result.correct and learning.reasoning_pending(challenge, record)
    finished = result.correct or challenge.answer_type == "prediction"
    return AttemptOut(
        correct=result.correct,
        feedback=result.misconception.feedback.get(language) if result.misconception else None,
        hints=[h.get(language) for h in challenge.hints[: record.hints_used]],
        # The explanation waits until the reasoning check is answered so it cannot give it away.
        explanation=challenge.explanation.get(language) if finished and not pending else None,
        reasoning=presenter.reasoning_view(challenge, language) if pending else None,
        next_challenge_id=_next_challenge(db, profile, challenge) if finished else None,
    )


@router.post("/challenges/{challenge_id}/hint", response_model=HintOut)
def hint(
    challenge_id: str,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
):
    challenge = _challenge(db, profile, challenge_id)
    record = learning.use_hint(db, profile.id, challenge)
    return HintOut(
        hints=[h.get(profile.language) for h in challenge.hints[: record.hints_used]],
        hint_count=len(challenge.hints),
    )


@router.post("/challenges/{challenge_id}/reveal", response_model=RevealOut)
def reveal(
    challenge_id: str,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
):
    """Show the answer because the student asked for it."""
    challenge = _challenge(db, profile, challenge_id)
    learning.reveal(db, profile.id, challenge)
    return RevealOut(
        answer=presenter.answer_text(challenge, profile.language),
        explanation=challenge.explanation.get(profile.language),
        next_challenge_id=_next_challenge(db, profile, challenge),
    )


@router.post("/challenges/{challenge_id}/reasoning", response_model=ReasoningResult)
def reasoning(
    challenge_id: str,
    payload: ReasoningInput,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
):
    challenge = _challenge(db, profile, challenge_id)
    correct = learning.answer_reasoning(db, profile.id, challenge, payload.option_id)
    return ReasoningResult(
        correct=correct,
        explanation=challenge.explanation.get(profile.language),
        next_challenge_id=_next_challenge(db, profile, challenge),
    )


@router.get("/diagnostic", response_model=list[ChallengeOut])
def diagnostic(profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db)):
    """Three optional textbook questions suited to the student's grade."""
    ids = [i for i in DIAGNOSTIC_IDS if CHALLENGE_BY_ID[i].min_grade <= profile.grade][:3]
    saved = insights.saved_ids(db, profile.id)
    return [insights.view(db, profile, i, saved) for i in ids]


@router.get("/concepts", response_model=list[ConceptOut])
def concepts(profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db)):
    by_concept = insights.masteries(learning.round_records(db, profile.id))
    return [
        ConceptOut(
            id=c.id,
            name=c.name.get(profile.language),
            subject=presenter.subject_ref(c.subject, profile.language),
            learning_objective=c.learning_objective.get(profile.language),
            challenge_ids=[
                ch.id for ch in CHALLENGES if ch.concept_id == c.id and ch.min_grade <= profile.grade
            ],
            evidence_count=by_concept[c.id].evidence_count,
        )
        for c in CONCEPTS
    ]


@router.get("/discoveries/saved", response_model=list[ChallengeOut])
def saved_discoveries(profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db)):
    ids = db.scalars(
        select(SavedDiscovery.challenge_id)
        .where(SavedDiscovery.profile_id == profile.id)
        .order_by(SavedDiscovery.created_at.desc())
    ).all()
    return [
        insights.view(db, profile, i, set(ids))
        for i in ids
        if challenge_store.find(db, profile.id, i)[0] is not None
    ]


@router.put("/discoveries/{challenge_id}/save", status_code=status.HTTP_204_NO_CONTENT)
def save_discovery(
    challenge_id: str,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
):
    _challenge(db, profile, challenge_id)
    if challenge_id not in insights.saved_ids(db, profile.id):
        db.add(SavedDiscovery(profile_id=profile.id, challenge_id=challenge_id))
        db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/discoveries/{challenge_id}/save", status_code=status.HTTP_204_NO_CONTENT)
def unsave_discovery(
    challenge_id: str,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
):
    db.execute(
        delete(SavedDiscovery).where(
            SavedDiscovery.profile_id == profile.id, SavedDiscovery.challenge_id == challenge_id
        )
    )
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def _object_view(obj: DemoObject, profile: StudentProfile) -> DemoObjectOut:
    """Offer the object's ideas at the student's grade, falling back to its default challenge."""
    eligible = [c for c in CHALLENGES if c.concept_id in obj.concept_ids and c.min_grade <= profile.grade]
    concept_ids = [i for i in obj.concept_ids if any(c.concept_id == i for c in eligible)] or obj.concept_ids
    challenge_id = obj.challenge_id
    if eligible and CHALLENGE_BY_ID[challenge_id].min_grade > profile.grade:
        challenge_id = eligible[0].id
    return DemoObjectOut(
        id=obj.id,
        name=obj.name.get(profile.language),
        notice=obj.notice.get(profile.language),
        concepts=[presenter.concept_ref(c, profile.language) for c in concept_ids],
        challenge_id=challenge_id,
    )


@router.get("/discover/objects", response_model=list[DemoObjectOut])
def demo_objects(profile: StudentProfile = Depends(current_profile)):
    return [_object_view(o, profile) for o in OBJECTS]


@router.get("/discover/objects/{object_id}", response_model=DemoObjectOut)
def demo_object(object_id: str, profile: StudentProfile = Depends(current_profile)):
    if object_id not in OBJECT_BY_ID:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Object not found.")
    return _object_view(OBJECT_BY_ID[object_id], profile)


@router.post("/discover/text", response_model=list[DemoObjectOut])
def discover_text(payload: TextDiscoveryInput, profile: StudentProfile = Depends(current_profile)):
    """Keyword match against the curated object library (no AI in this phase)."""
    text = payload.description.casefold()
    matches = [o for o in OBJECTS if any(k.casefold() in text for k in o.keywords)]
    return [_object_view(o, profile) for o in matches]
