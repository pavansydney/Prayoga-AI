"""Student-initiated coaching and practice planning on owned Studio work."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.database import get_db
from app.core.errors import AIError
from app.core.security import current_profile
from app.models import StudentProfile
from app.services import challenges, learning
from app.services.ai import coaching
from app.services.ai.deps import get_ai_settings, get_llm
from app.services.ai.llm import SarvamLLMService
from app.services.studio.journey import journey
from app.services.usage import AIAction, single_flight

router = APIRouter(tags=["coaching"])


def context(challenge_id, db, profile, settings):
    if not settings.ai_generation_enabled:
        raise AIError("disabled", "Coaching disabled.", 503)
    question, row = challenges.find(db, profile.id, challenge_id)
    if row is None or question is None:
        raise HTTPException(404, "Challenge not found.")
    record = learning.latest_round(db, profile.id, challenge_id)
    if not record or not record.attempts_count:
        raise HTTPException(409, "Try the challenge first.")
    return question, record, AIAction(db, profile.id, settings)


@router.post("/challenges/{challenge_id}/coach")
async def coach(
    challenge_id: str,
    db: Session = Depends(get_db),
    profile: StudentProfile = Depends(current_profile),
    llm: SarvamLLMService = Depends(get_llm),
    settings: Settings = Depends(get_ai_settings),
):
    question, record, action = context(challenge_id, db, profile, settings)
    if record.revealed_at or record.reasoning_correct:
        raise HTTPException(409, "This round is complete.")
    with single_flight("evaluate", profile.id):
        text = await coaching.coach(llm.client, action, question, profile.language, not record.solved_at)
        if record.reasoning_score is None:
            record.first_assisted = True
            db.commit()
        return {"text": text}


@router.post("/challenges/{challenge_id}/plan")
async def plan(
    challenge_id: str,
    db: Session = Depends(get_db),
    profile: StudentProfile = Depends(current_profile),
    llm: SarvamLLMService = Depends(get_llm),
    settings: Settings = Depends(get_ai_settings),
):
    question, record, action = context(challenge_id, db, profile, settings)
    if not record.solved_at:
        raise HTTPException(409, "Solve a challenge first.")
    steps = journey(db, profile, question.concept_id).steps
    with single_flight("plan", profile.id):
        text = await coaching.plan(
            llm.client,
            action,
            question.concept_id,
            profile.language,
            sum(s.method == "independent" for s in steps),
            sum(s.method == "assisted" for s in steps),
        )
        return {"text": text}
