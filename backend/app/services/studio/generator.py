"""Personalized challenge generation and cross-context transfer."""

import logging
import random
import uuid
from dataclasses import dataclass

from pydantic import BaseModel, create_model
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.content.blueprints import BLUEPRINT_BY_ID, SCENE_BY_ID, SCENES, Scene
from app.core.errors import AIError
from app.engines.narrative import narrative_problems, numbers_in
from app.engines.scoring import concept_mastery
from app.models import ChallengeRound, GeneratedChallenge, StudentProfile
from app.services import learning
from app.services.ai.llm import SarvamLLMService
from app.services.challenges import calculation_for, format_values, template_fields
from app.services.usage import AIAction

logger = logging.getLogger("uvicorn.error")

LANGUAGE_NAMES = {"en-IN": "English", "te-IN": "Telugu, in Telugu script", "hi-IN": "Hindi, in Devanagari script"}
CONCEPT_ORDER = (
    "percentages", "unit-rates", "fractions", "ratios", "speed-time",
    "averages", "profit-loss", "geometry", "probability", "unit-conversion",
)
CONTEXT_ORDER = ("cricket", "shopping", "mobile", "travel", "cooking", "household", "environment", "school")
NARRATIVE_ATTEMPTS = 2


class Narrative(BaseModel):
    title: str
    story: str
    question: str
    hint1: str
    hint2: str


@dataclass
class Generated:
    row: GeneratedChallenge
    ai_error: str | None = None


def context_rank(scene: Scene) -> tuple:
    return (scene.academic, CONTEXT_ORDER.index(scene.context))


def eligible(grade: int) -> list[Scene]:
    return [s for s in SCENES if BLUEPRINT_BY_ID[s.blueprint].min_grade <= grade]


def concept_of(scene: Scene) -> str:
    return BLUEPRINT_BY_ID[scene.blueprint].concept_id


def choose_scene(db: Session, profile: StudentProfile, concept: str | None, context: str | None) -> Scene:
    """Honour the request where possible; otherwise follow evidence, then interests."""
    scenes = eligible(profile.grade)
    if concept:
        pool = [s for s in scenes if concept_of(s) == concept]
        if context:
            pool = [s for s in pool if s.context == context]
    else:
        pool = [s for s in scenes if s.context == context] if context else []
        if not context:
            pool = [s for s in scenes if set(s.interests) & set(profile.interests)] or scenes
    if not pool:
        raise AIError("unsupported_concept", "That topic isn't available for this class yet.", 422)
    rounds = learning.round_records(db, profile.id)
    matches_interest = set(profile.interests)

    def rank(scene: Scene):
        evidence = concept_mastery(concept_of(scene), rounds).evidence_count
        order = CONCEPT_ORDER.index(concept_of(scene))
        return (scene.academic, evidence, not (set(scene.interests) & matches_interest), order, context_rank(scene))

    return min(pool, key=rank)


def transfer_scene(db: Session, profile: StudentProfile, concept: str, current_context: str | None) -> Scene:
    """The same concept somewhere new: unsolved contexts first, textbook last."""
    solved = {
        row.context_key
        for row in db.scalars(
            select(GeneratedChallenge)
            .join(ChallengeRound, ChallengeRound.challenge_id == GeneratedChallenge.id)
            .where(
                GeneratedChallenge.profile_id == profile.id,
                GeneratedChallenge.concept_id == concept,
                ChallengeRound.solved_at.is_not(None),
            )
        )
    }
    pool = [s for s in eligible(profile.grade) if concept_of(s) == concept and s.context != current_context]
    if not pool:
        raise AIError("no_transfer", "There is no other situation for this idea yet.", 404)
    if all(scene.context in solved for scene in pool):
        # Rotate after a complete tour instead of looping over the first two settings.
        ordered = sorted(
            {s.context for s in pool} | {current_context}, key=CONTEXT_ORDER.index,
        ) if current_context else []
        if ordered:
            following = ordered[(ordered.index(current_context) + 1) % len(ordered)]
            pool = [scene for scene in pool if scene.context == following]
    return min(pool, key=lambda s: (s.context in solved, context_rank(s)))


def context_type_for(db: Session, profile: StudentProfile, scene: Scene) -> str:
    if scene.academic:
        return "academic"
    concept = concept_of(scene)
    contexts = {
        row.id: row.context_key
        for row in db.scalars(select(GeneratedChallenge).where(GeneratedChallenge.profile_id == profile.id))
    }
    tried = {
        contexts[r.challenge_id] for r in learning.round_records(db, profile.id)
        if r.concept_id == concept and r.is_evidence and r.challenge_id in contexts
        and r.context_type != "academic"
    }
    return "unfamiliar" if tried and scene.context not in tried else "familiar"


def choose_params(scene: Scene, difficulty: int, rng: random.Random) -> dict:
    if scene.id == "unit-rate-travel":
        hours = rng.choice([2, 3, 4])
        return {"total": hours * rng.choice([40, 50, 60, 75]), "count": hours}
    if scene.id == "unit-rate-mobile":
        return rng.choice([{"total": 300, "count": 24}, {"total": 180, "count": 12}, {"total": 250, "count": 20}])
    blueprint = BLUEPRINT_BY_ID[scene.blueprint]
    for _ in range(200):
        params = blueprint.params(rng, difficulty)
        answer = calculation_for(scene.id, params).value()
        if answer > 0 and abs(answer - round(answer, 2)) < 1e-9 and answer not in params.values():
            return params
    raise AIError("invalid_parameters", "Could not build a fair question. Try again.", 500)


def _prompt(scene: Scene, params: dict, language: str, profile: StudentProfile) -> tuple[str, str]:
    reference = template_fields(scene.id, params, language)
    quantities = "; ".join(f"{scene.roles[k]} = {v}" for k, v in format_values(params).items() if k in scene.roles)
    system = (
        "You write maths word problems for Indian school students aged 10 to 15. "
        f"Write only in {LANGUAGE_NAMES[language]}. Write every number with digits 0-9. "
        "Retell the reference problem as a short, lively everyday story. Rules: keep every quantity exactly and "
        "keep what each one means; never add any other number; never give or compute the answer; nothing unsafe; "
        "no real people. title: up to 8 words. story: 1 or 2 sentences that contain all the quantities. "
        "question: 1 sentence. hint1: a friendly idea hint without numbers. hint2: a method hint without numbers."
    )
    user = (
        f"Class {profile.grade}. Interests: {', '.join(profile.interests)}. Setting: {scene.context}.\n"
        f"Quantities: {quantities}\n"
        f"Reference story: {reference['story']}\nReference question: {reference['question']}\n"
        f"Reference hints: {reference['hint1']} | {reference['hint2']}"
    )
    return system, user


async def _quantities_match(
    llm: SarvamLLMService, action: AIAction, scene: Scene, params: dict, fields: dict
) -> bool:
    """A second, blind read of the story catches quantities whose meanings were swapped."""
    model = create_model("Quantities", **{name: (float, ...) for name in params if name in scene.roles})
    roles = "\n".join(f"- {name}: {scene.roles[name]}" for name in model.model_fields)
    read, _ = await llm.complete(
        action,
        "verify_quantities",
        "Read the maths word problem and report each quantity exactly as the problem states it.",
        f"Problem: {fields['story']} {fields['question']}\nQuantities to report:\n{roles}",
        model,
        temperature=0.0,
        max_tokens=300,
    )
    return all(abs(getattr(read, name) - params[name]) < 1e-6 for name in model.model_fields)


async def narrate(
    llm: SarvamLLMService, action: AIAction, scene: Scene, params: dict, language: str, profile: StudentProfile
) -> tuple[dict | None, str | None]:
    """Ask Sarvam to retell the problem. Returns (fields, None) or (None, reason)."""
    answer = calculation_for(scene.id, params).value()
    quantities = {float(v) for k, v in params.items() if k in scene.roles}
    reference = template_fields(scene.id, params, language)
    allowed = set(numbers_in(" ".join(reference.values()))) - quantities
    if concept_of(scene) == "percentages":
        allowed.add(100.0)  # "out of every 100" is part of the idea, not a new quantity
    system, user = _prompt(scene, params, language, profile)
    reason = "validation_failed"
    for attempt in range(NARRATIVE_ATTEMPTS):
        if attempt:
            user += (
                "\nPrevious version failed validation. Copy the reference question exactly. "
                "Use no digits in the title or hints. Keep units and quantities unchanged."
            )
        try:
            narrative, _id = await llm.complete(
                action, "generate_challenge", system, user, Narrative, temperature=0.6, max_tokens=900
            )
            fields = {k: v.strip() for k, v in narrative.model_dump().items()}
            # Keep a good story when an isolated hint introduces an extra number.
            for key in ("hint1", "hint2", "title"):
                if numbers_in(fields[key]):
                    fields[key] = reference[key]
            problems = narrative_problems(fields, language, quantities, allowed, answer)
            if not problems and await _quantities_match(llm, action, scene, params, fields):
                return fields, None
            logger.warning("Rejected generated challenge: %s", "; ".join(problems) or "quantities do not match")
        except AIError as error:
            if error.code != "invalid_response":
                return None, error.code
            reason = error.code
    return None, reason


async def generate(
    db: Session,
    profile: StudentProfile,
    scene: Scene,
    *,
    language: str,
    difficulty: int | None,
    llm: SarvamLLMService | None,
    action: AIAction,
    rng: random.Random | None = None,
    receipt: dict | None = None,
) -> Generated:
    if difficulty is None:
        history = concept_mastery(concept_of(scene), learning.round_records(db, profile.id))
        difficulty = history.difficulty_level if history.evidence_count else (2 if profile.grade >= 8 else 1)
    params = receipt if receipt is not None else choose_params(scene, difficulty, rng or random.Random())
    context_type = context_type_for(db, profile, scene)

    fields, reason = None, "disabled"
    if llm is not None:
        fields, reason = await narrate(llm, action, scene, params, language, profile)

    if not fields:
        code = reason or "validation_failed"
        status = 429 if code in {"rate_limited", "daily_limit"} else 503
        raise AIError(code, "No verified AI challenge was generated. Please try again.", status)

    row = GeneratedChallenge(
        id=f"gen-{uuid.uuid4().hex[:16]}",
        profile_id=profile.id,
        scene_id=scene.id,
        concept_id=concept_of(scene),
        context_key=scene.context,
        context_type=context_type,
        difficulty=difficulty,
        params=params,
        narratives={language: fields},
    )
    db.add(row)
    db.commit()
    return Generated(row, reason)


def scene_for(row: GeneratedChallenge) -> Scene:
    return SCENE_BY_ID[row.scene_id]
