"""One place to look up curated or generated challenges."""

import random

from sqlalchemy.orm import Session

from app.content.blueprints import BLUEPRINT_BY_ID, SCENE_BY_ID
from app.content.catalog import CHALLENGE_BY_ID
from app.content.schema import LANGUAGES, Calculation, Challenge, Misconception, T, Text
from app.models import GeneratedChallenge

TRY_THIS = T("Try this: {e} = ?", "ఇలా ప్రయత్నించండి: {e} = ?", "ऐसे करके देखें: {e} = ?")
LANGUAGE_KEYS = {"en-IN": "en", "te-IN": "te", "hi-IN": "hi"}


def format_values(params: dict) -> dict[str, str]:
    values = {key: f"{value:g}" for key, value in params.items()}
    if "overs" in params:
        whole = int(params["overs"])
        values["ball_count"] = str(whole * 6 + round((params["overs"] - whole) * 10))
    return values


def ordered_params(blueprint_id: str, params: dict) -> list[float]:
    order = BLUEPRINT_BY_ID[blueprint_id].params(random.Random(0), 1)
    return [params[name] for name in order]


def calculation_for(scene_id: str, params: dict) -> Calculation:
    blueprint = BLUEPRINT_BY_ID[SCENE_BY_ID[scene_id].blueprint]
    return Calculation(formula=blueprint.formula, args=tuple(ordered_params(blueprint.id, params)))


def with_unit(value: float, unit: str | None) -> str:
    number = f"{value:g}"
    if unit == "₹":
        return f"₹{number}"
    if unit == "%":
        return f"{number}%"
    return f"{number} {unit}" if unit else number


def template_fields(scene_id: str, params: dict, language: str) -> dict[str, str]:
    scene = SCENE_BY_ID[scene_id]
    blueprint = BLUEPRINT_BY_ID[scene.blueprint]
    values = format_values(params)
    return {
        "title": scene.title.get(language),
        "story": scene.story.get(language).format(**values),
        "question": scene.question.get(language).format(**values),
        "hint1": blueprint.hint1.get(language),
        "hint2": blueprint.hint2.get(language),
    }


def build(row: GeneratedChallenge) -> Challenge:
    scene = SCENE_BY_ID[row.scene_id]
    blueprint = BLUEPRINT_BY_ID[scene.blueprint]
    calculation = calculation_for(row.scene_id, row.params)
    answer = calculation.value()
    expression = blueprint.expression.format(**format_values(row.params))
    by_language = {
        language: row.narratives.get(language) or template_fields(row.scene_id, row.params, language)
        for language in LANGUAGES
    }

    def text(key: str) -> Text:
        return Text(**{LANGUAGE_KEYS[lang]: by_language[lang][key] for lang in LANGUAGES})

    def localized(source: Text, **values) -> Text:
        return Text(**{k: getattr(source, k).format(**values) for k in LANGUAGE_KEYS.values()})

    explanation = Text(
        **{
            key: f"{expression} = {with_unit(answer, scene.unit)}. {getattr(blueprint.hint2, key)}"
            for key in LANGUAGE_KEYS.values()
        }
    )
    mistakes = [
        Misconception(match=float(round(m.value(row.params), 4)), code=m.code, feedback=m.feedback)
        for m in blueprint.mistakes
        if abs(m.value(row.params) - answer) > 0.01
    ]
    return Challenge(
        id=row.id,
        concept_id=row.concept_id,
        context_type=row.context_type,
        answer_type="numeric",
        difficulty=row.difficulty,
        min_grade=blueprint.min_grade,
        interests=list(scene.interests),
        title=text("title"),
        context=text("story"),
        question=text("question"),
        calculation=calculation,
        unit=scene.unit,
        hints=[text("hint1"), text("hint2"), localized(TRY_THIS, e=expression)],
        explanation=explanation,
        misconceptions=mistakes,
    )


def find(db: Session, profile_id: str, challenge_id: str) -> tuple[Challenge | None, GeneratedChallenge | None]:
    if challenge_id in CHALLENGE_BY_ID:
        return CHALLENGE_BY_ID[challenge_id], None
    row = db.get(GeneratedChallenge, challenge_id)
    if row is None or row.profile_id != profile_id:
        return None, None
    return build(row), row
