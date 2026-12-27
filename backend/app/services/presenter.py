"""Turn multilingual content into localized API views."""

import re
from hashlib import sha256

from app.content.blueprints import SCENE_BY_ID
from app.content.catalog import CONCEPT_BY_ID
from app.content.concepts import SUBJECTS
from app.content.schema import Challenge, Concept, Mission, Option, same
from app.models import ChallengeRound, GeneratedChallenge
from app.schemas import (
    ChallengeOut,
    Given,
    MissionFieldOut,
    MissionOut,
    Named,
    OptionOut,
    ReasoningOut,
    SliderOut,
)
from app.services.challenges import OPEN, format_values
from app.services.learning import is_stale


def concept_for(concept_id: str) -> Concept:
    if concept_id in CONCEPT_BY_ID:
        return CONCEPT_BY_ID[concept_id]
    name = same(concept_id.replace("-", " ").title())
    return Concept(
        id=concept_id, subject="mathematics", name=name, learning_objective=name, real_world=name, related=[]
    )


def concept_ref(concept_id: str, language: str) -> Named:
    return Named(id=concept_id, name=concept_for(concept_id).name.get(language))


def subject_ref(subject: str, language: str) -> Named:
    return Named(id=subject, name=SUBJECTS[subject].get(language))


def option_views(seed: str, options: list[Option], language: str) -> list[OptionOut]:
    """Stable per-question order that does not depend on which option is correct."""
    if not all(o.id.isdigit() for o in options):
        options = sorted(options, key=lambda o: sha256(f"{seed}:{o.id}".encode()).digest())
    return [OptionOut(id=o.id, text=o.text.get(language)) for o in options]


def challenge_view(
    challenge: Challenge,
    language: str,
    grade: int,
    record: ChallengeRound | None = None,
    saved: bool = False,
    reasons: list[str] | None = None,
    generated: GeneratedChallenge | None = None,
) -> ChallengeOut:
    concept = concept_for(challenge.concept_id)
    source, context_key, givens = "curated", None, []
    topic = concept_ref(concept.id, language)
    setting = None
    if generated is not None and generated.scene_id == OPEN:
        source = "ai"
        wording = generated.narratives[language]
        topic = Named(id=concept.id, name=wording["topic"])
        context_key, setting = generated.context_key, wording["setting"]
        givens = [
            Given(key=str(i), label=label, value=f"{value:.15g}")
            for i, (label, value) in enumerate(zip(wording["labels"], generated.params["values"], strict=True))
        ]
    elif generated is not None:
        scene = SCENE_BY_ID[generated.scene_id]
        source = "ai" if language in generated.narratives else "template"
        context_key = generated.context_key
        values = format_values(generated.params)
        givens = [Given(key=k, label=v.get(language), value=values[k]) for k, v in scene.labels.items()]
    if record and is_stale(record):
        record = None
    if record is None:
        status = "new"
    elif record.solved_at:
        status = "solved"
    elif record.revealed_at:
        status = "revealed"
    else:
        status = "in_progress"
    hints_used = record.hints_used if record else 0
    return ChallengeOut(
        id=challenge.id,
        concept=topic,
        setting=setting,
        subject=subject_ref(concept.subject, language),
        context_type=challenge.context_type,
        answer_type=challenge.answer_type,
        difficulty=challenge.difficulty,
        grade=grade,
        language=language,
        estimated_minutes=challenge.minutes,
        title=challenge.title.get(language),
        context=challenge.context.get(language),
        question=challenge.question.get(language),
        options=option_views(challenge.id, challenge.options, language),
        unit=challenge.unit,
        unit_choices=challenge.unit_choices,
        slider=SliderOut(**challenge.slider.model_dump()) if challenge.slider else None,
        learning_objective=concept.learning_objective.get(language),
        real_world_application=concept.real_world.get(language),
        related=[concept_ref(c, language) for c in concept.related],
        hint_count=len(challenge.hints),
        hints=[h.get(language) for h in challenge.hints[:hints_used]],
        status=status,
        saved=saved,
        reasons=reasons or [],
        source=source,
        context_key=context_key,
        givens=givens,
    )


def spoken_question(challenge: Challenge, language: str) -> str:
    """What the Listen button reads: the situation, the question and any choices."""
    parts = [challenge.context.get(language), challenge.question.get(language)]
    parts += [o.text.get(language) for o in challenge.options]
    return ". ".join(re.sub(r"[.\u0964]\s*$", "", p) for p in parts)


def reasoning_view(challenge: Challenge, language: str) -> ReasoningOut:
    return ReasoningOut(
        question=challenge.reasoning.question.get(language),
        options=option_views(f"{challenge.id}:why", challenge.reasoning.options, language),
    )


def answer_text(challenge: Challenge, language: str) -> str:
    if challenge.answer_type in ("mcq", "prediction"):
        return next(o.text.get(language) for o in challenge.options if o.id == challenge.correct_option)
    value = f"{challenge.calculation.value():.15g}"
    if challenge.unit == "₹":
        return f"₹{value}"
    return f"{value} {challenge.unit}" if challenge.unit else value


def mission_view(mission: Mission, language: str, status: str) -> MissionOut:
    t = lambda text: text.get(language)  # noqa: E731
    return MissionOut(
        id=mission.id,
        concept=concept_ref(mission.concept_id, language),
        difficulty=mission.difficulty,
        estimated_minutes=mission.minutes,
        title=t(mission.title),
        objective=t(mission.objective),
        materials=[t(m) for m in mission.materials],
        instructions=[t(i) for i in mission.instructions],
        safety=t(mission.safety),
        observations=t(mission.observations),
        submission=t(mission.submission),
        criteria=[t(c) for c in mission.criteria],
        fields=[
            MissionFieldOut(
                id=f.id,
                kind=f.kind,
                label=t(f.label),
                options=[OptionOut(id=o.id, text=t(o.text)) for o in f.options],
            )
            for f in mission.fields
        ],
        status=status,
    )
