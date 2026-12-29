"""Ask PRAYOGA: understand a request, generate challenges, evaluate answers and transfer ideas."""

import hashlib
import re
from collections import OrderedDict
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.content.catalog import CONCEPT_BY_ID
from app.content.schema import Challenge
from app.core.config import Settings
from app.core.database import get_db
from app.core.errors import AIError
from app.core.security import current_profile
from app.engines.evaluation import InvalidAnswer
from app.engines.experiment import experiments
from app.engines.semantics import constraints, eligible
from app.engines.spoken_numbers import extract_numbers
from app.models import GeneratedChallenge, StudentProfile
from app.schemas.studio import (
    AIStatusOut,
    AskInput,
    AskOut,
    EvaluateInput,
    EvaluateOut,
    GenerateInput,
    Journey,
    StudioChallengeOut,
    TransferInput,
    TranslationInput,
)
from app.services import challenges, learning, presenter
from app.services.ai.deps import get_ai_settings, get_llm
from app.services.ai.llm import SarvamLLMService
from app.services.ai.translation import translate_question
from app.services.studio import generator, passport, tutor
from app.services.studio.intent import understand
from app.services.studio.journey import journey
from app.services.usage import AIAction, single_flight, usage_today

router = APIRouter(tags=["ask prayoga"])

DIFFICULTY = {"easy": 1, "medium": 2, "hard": 3}
_assessments: OrderedDict[str, tutor.Evaluation] = OrderedDict()


def clear_assessment_cache() -> None:
    _assessments.clear()


def _action(db: Session, profile: StudentProfile, settings: Settings) -> AIAction:
    return AIAction(db, profile.id, settings)


def _ai(llm: SarvamLLMService, settings: Settings) -> SarvamLLMService | None:
    return llm if settings.ai_generation_enabled else None


@router.get("/ai/status", response_model=AIStatusOut)
def ai_status(
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_ai_settings),
):
    return AIStatusOut(
        voice_agent=settings.voice_agent_ready,
        planner=bool(settings.sarvam_planner_id and settings.ai_generation_enabled),
        translation=settings.ai_translation_enabled,
        key_present=bool(settings.sarvam_api_key.get_secret_value().strip()),
        generation=settings.ai_generation_enabled,
        voice_input=settings.voice_input_enabled,
        llm_model=settings.sarvam_llm_model,
        stt_model=settings.sarvam_stt_model,
        tts_model=settings.sarvam_tts_model,
        max_recording_seconds=settings.ai_max_audio_duration_seconds,
        usage_last_24h=usage_today(db, settings),
    )


@router.post("/ask/understand", response_model=AskOut)
async def ask(
    payload: AskInput,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
    llm: SarvamLLMService = Depends(get_llm),
    settings: Settings = Depends(get_ai_settings),
):
    with single_flight("ask", profile.id):
        result = await understand(_ai(llm, settings), _action(db, profile, settings), payload.text.strip())
    return AskOut(concept=result.concept, context=result.context, source="ai")


async def _generate(
    db: Session,
    profile: StudentProfile,
    llm: SarvamLLMService | None,
    settings: Settings,
    language: str,
    difficulty: int | None,
    **design,
) -> StudioChallengeOut:
    result = await generator.generate(
        db,
        profile,
        language=language,
        difficulty=difficulty,
        **design,
        llm=llm,
        action=_action(db, profile, settings),
    )
    challenge = challenges.build(result.row)
    view = presenter.challenge_view(challenge, language, profile.grade, generated=result.row)
    return StudioChallengeOut(
        challenge=view,
        journey=journey(db, profile, result.row.concept_id, result.row.id),
        ai_error=result.ai_error,
    )


@router.post("/challenges/generate", response_model=StudioChallengeOut)
async def generate_challenge(
    payload: GenerateInput,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
    llm: SarvamLLMService = Depends(get_llm),
    settings: Settings = Depends(get_ai_settings),
):
    concept = None if payload.concept in (None, "unspecified") else payload.concept
    context = None if payload.context in (None, "unspecified") else payload.context
    if payload.grade:
        profile.grade = payload.grade  # for this request only; not committed to the profile
        db.expunge(profile)
    if payload.receipt:
        amount = Decimal(str(payload.receipt.total)) * 100
        if amount % 1 or (not payload.receipt.goal and amount % payload.receipt.count):
            raise AIError("receipt_line", "Use a line with an exact unit price in paise.", 422)
        concept, context = None if payload.receipt.goal else "unit-rates", "shopping"
    with single_flight("generate", profile.id):
        return await _generate(
            db, profile, _ai(llm, settings), settings, payload.language or profile.language,
            DIFFICULTY.get(payload.difficulty) if payload.difficulty else None,
            request=payload.request, concept=concept, context=context, subject=payload.subject,
            receipt=payload.receipt.model_dump(exclude_none=True) if payload.receipt else None,
        )


def _resolve(db: Session, profile: StudentProfile, challenge_id: str) -> tuple[Challenge, GeneratedChallenge | None]:
    challenge, row = challenges.find(db, profile.id, challenge_id)
    if challenge is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Challenge not found.")
    return challenge, row


def _lab(row):
    if not row or not row.params.get("review_expression"):
        return []
    params = row.params
    en = row.narratives["en-IN"]
    rules = params.get("rules") or constraints(
        row.concept_id, en["story"], en["question"], params.get("unit", ""), params["values"],
    )
    return experiments({**params, "rules": rules})


@router.get("/skills/recent")
def recent(profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db)):
    rows = db.scalars(select(GeneratedChallenge).where(
        GeneratedChallenge.profile_id == profile.id, GeneratedChallenge.scene_id == challenges.OPEN,
    ).order_by(GeneratedChallenge.created_at.desc(), GeneratedChallenge.id).limit(20))
    return [dict(id=row.id, topic=row.narratives[profile.language]["topic"],
                 title=row.narratives[profile.language]["title"], field=bool(row.params.get("field_mission")))
            for row in rows if eligible(row)]


@router.get("/challenges/{challenge_id}/resume")
def resume(challenge_id: str, profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db)):
    challenge, row = _resolve(db, profile, challenge_id)
    if not row or row.scene_id != challenges.OPEN:
        raise HTTPException(404, "Unknown lesson.")
    record = learning.latest_round(db, profile.id, row.id)
    if record and learning.is_stale(record):
        record = None
    complete = passport.complete(row, record)
    return dict(
        challenge=presenter.challenge_view(challenge, profile.language, profile.grade, record, generated=row),
        journey=journey(db, profile, row.concept_id, row.id),
        ai_error=None,
        gap=row.params.get("gap") if complete else None,
        explain=bool(record and record.solved_at and not complete),
        solution=challenge.explanation.get(profile.language) if complete else None,
        experiments=_lab(row) if complete else [],
    )


@router.get("/skills/passport")
def skills(profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db)):
    return passport.passport(db, profile)


@router.post("/challenges/{challenge_id}/roadmap", response_model=passport.Roadmap)
async def roadmap(
    challenge_id: str, profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db),
    llm: SarvamLLMService = Depends(get_llm), settings: Settings = Depends(get_ai_settings),
):
    _, row = _resolve(db, profile, challenge_id)
    record = learning.latest_round(db, profile.id, challenge_id)
    with single_flight("roadmap", profile.id):
        return await passport.roadmap(db, profile, row, record, _ai(llm, settings), _action(db, profile, settings))


@router.post("/challenges/{challenge_id}/translate")
async def translate(
    challenge_id: str, payload: TranslationInput,
    profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db),
    llm: SarvamLLMService = Depends(get_llm), settings: Settings = Depends(get_ai_settings),
):
    challenge, _ = _resolve(db, profile, challenge_id)
    if not settings.ai_translation_enabled:
        raise AIError("disabled", "Translation is disabled.", 503)
    if payload.source == payload.target:
        raise InvalidAnswer("Choose a different language.")
    source = f"{challenge.context.get(payload.source)} {challenge.question.get(payload.source)}"
    with single_flight("translate", profile.id, challenge_id):
        text = await translate_question(
            llm.client, _action(db, profile, settings), source, payload.source, payload.target
        )
    return {"text": text, "language": payload.target}


@router.post("/challenges/{challenge_id}/transfer", response_model=StudioChallengeOut)
async def transfer(
    challenge_id: str,
    payload: TransferInput | None = None,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
    llm: SarvamLLMService = Depends(get_llm),
    settings: Settings = Depends(get_ai_settings),
):
    challenge, row = _resolve(db, profile, challenge_id)
    previous = learning.latest_round(db, profile.id, challenge_id)
    setting = payload.setting.strip() if payload else ""
    skill = challenge.concept_id.replace("-", " ")
    instruction = f"Teach {skill} in a different real-world setting. "
    if previous and previous.reasoning_correct and not previous.first_assisted and previous.first_correct:
        instruction += "The learner explained it independently. Use fresh numbers and a new application of this skill."
    else:
        instruction += "Give a simpler application with clear quantities so the learner can try without hints."
    observations = payload.observations if payload else ""
    if observations:
        instruction += " Build the problem around these observed quantities, preserving their units: " + observations
    if setting:
        instruction += " The learner wants this setting: " + setting
    with single_flight("generate", profile.id):
        return await _generate(
            db, profile, _ai(llm, settings), settings, profile.language, None,
            concept=challenge.concept_id, transfer=True, current=row.context_key if row else None,
            request=instruction, observations=observations,
        )


@router.get("/concepts/{concept_id}/journey", response_model=Journey)
def concept_journey(
    concept_id: str, profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db)
):
    result = journey(db, profile, concept_id)
    if concept_id not in CONCEPT_BY_ID and not result.steps:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Concept not found.")
    return result


def _cache_key(*parts) -> str:
    return hashlib.sha256("\x1f".join(str(p) for p in parts).encode()).hexdigest()


@router.post("/challenges/{challenge_id}/evaluate", response_model=EvaluateOut)
async def evaluate(
    challenge_id: str,
    payload: EvaluateInput,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
    llm: SarvamLLMService = Depends(get_llm),
    settings: Settings = Depends(get_ai_settings),
):
    challenge, _row = _resolve(db, profile, challenge_id)
    answer = (payload.answer or "").strip()
    explanation = " ".join((payload.explanation or "").split())
    language = profile.language

    with single_flight("evaluate", profile.id, challenge_id):
        value, correct, misconception_feedback = None, None, None
        if answer:
            if challenge.answer_type in ("numeric", "slider"):
                numbers = set(extract_numbers(answer))
                if len(numbers) != 1:
                    return _clarify(language, numbers)
                value = numbers.pop()
                submitted = str(value)
            else:
                submitted = answer
            record, result = learning.submit_attempt(db, profile.id, challenge, submitted, None, "studio")
            correct = result.correct
            misconception_feedback = result.misconception.feedback.get(language) if result.misconception else None
        else:
            record = learning.latest_round(db, profile.id, challenge_id)
            if record is None or record.solved_at is None:
                raise InvalidAnswer("Answer the question first, then explain your method.")
            correct = True

        if correct and not explanation:
            evaluation = tutor.rules_evaluation(language, True, "", None)
        elif explanation and tutor.looks_like_guess(explanation):
            evaluation = tutor.rules_evaluation(language, correct, explanation, misconception_feedback)
        else:
            prior = record.feedback if record.feedback_language == language else None
            key = _cache_key(profile.id, challenge.id, language, value, correct, explanation, prior)
            evaluation = _assessments.get(key) if settings.ai_cache_enabled else None
            if evaluation is None:
                ai = _ai(llm, settings)
                if ai is None:
                    evaluation = tutor.rules_evaluation(
                        language, correct, explanation, misconception_feedback, "disabled"
                    )
                else:
                    evaluation = await tutor.assess(
                        ai,
                        _action(db, profile, settings),
                        challenge,
                        language,
                        profile.grade,
                        str(value) if value is not None else None,
                        correct,
                        explanation,
                        misconception_feedback,
                        prior,
                    )
                if evaluation.source == "ai":
                    _assessments[key] = evaluation
                    while len(_assessments) > 128:
                        _assessments.popitem(last=False)

        if (correct and explanation and evaluation.status != "verified"
                and not evaluation.ai_error and record.reasoning_score is None):
            # A repaired method is useful learning but requires a fresh independent check.
            record.first_assisted = True
        if _row and _row.scene_id == challenges.OPEN and evaluation.misconception:
            # Retain a short diagnosis only, never audio or the learner's explanation.
            gap = evaluation.misconception
            if re.fullmatch(r"[a-zA-Z -]{3,70}", gap):
                _row.params = {**_row.params, "gap": gap}
        if correct:
            if _row and _row.scene_id == challenges.OPEN and evaluation.status == "verified":
                _row.params = {**_row.params, "repaired": record.id}
            learning.record_reasoning(db, record, evaluation.status, evaluation.score, explanation)
        record.feedback, record.feedback_language = evaluation.feedback, language
        db.commit()

        next_action = (
            "retry_with_hint" if not correct
            else "explain_reasoning" if evaluation.status != "verified"
            else "transfer_challenge"
        )
        done = next_action == "transfer_challenge"
        return EvaluateOut(
            answer_correct=correct,
            reasoning_status=evaluation.status,
            reasoning_score=evaluation.score,
            identified_misconception=evaluation.misconception,
            feedback=evaluation.feedback,
            next_action=next_action,
            hint_required=not correct,
            answer_heard=value,
            hints=[h.get(language) for h in challenge.hints[: record.hints_used]],
            explanation=challenge.explanation.get(language) if done else None,
            experiments=_lab(_row) if done and _row else [],
            feedback_source=evaluation.source,
            ai_error=evaluation.ai_error,
        )


CLARIFY = {
    "en-IN": (
        "I heard more than one number. Which one is your answer?",
        "I couldn't find a number. Say or type just your answer.",
    ),
    "te-IN": (
        "ఒకటి కంటే ఎక్కువ సంఖ్యలు వినిపించాయి. మీ జవాబు ఏది?",
        "సంఖ్య కనబడలేదు. మీ జవాబు సంఖ్య మాత్రమే చెప్పండి లేదా టైప్ చేయండి.",
    ),
    "hi-IN": (
        "एक से ज़्यादा संख्याएँ सुनीं। आपका उत्तर कौन-सा है?",
        "कोई संख्या नहीं मिली। बस अपना उत्तर बोलें या लिखें।",
    ),
}


def _clarify(language: str, numbers: set[float]) -> EvaluateOut:
    several, none = CLARIFY[language]
    return EvaluateOut(
        answer_correct=None,
        reasoning_status="unclear",
        reasoning_score=None,
        identified_misconception=None,
        feedback=several if numbers else none,
        next_action="clarify_answer",
        hint_required=False,
    )
