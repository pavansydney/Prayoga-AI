"""Deterministic answer evaluation. Student input is parsed, never executed."""

import math
import unicodedata
from dataclasses import dataclass

from app.content.schema import Challenge, Misconception
from app.engines.units import convert


class InvalidAnswer(ValueError):
    pass


@dataclass(frozen=True)
class Evaluation:
    correct: bool
    misconception: Misconception | None = None


def parse_number(raw: str) -> float:
    """Parse a number, accepting rupee signs, commas and Indian-script digits."""
    cleaned = "".join(
        str(unicodedata.digit(ch)) if ch.isdigit() else ch
        for ch in str(raw).strip()
        if ch not in ",₹ "
    )
    try:
        value = float(cleaned)
    except ValueError:
        raise InvalidAnswer("Enter a number.") from None
    if not math.isfinite(value):
        raise InvalidAnswer("Enter a number.")
    return value


def _close(a: float, b: float, tolerance: float) -> bool:
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=max(tolerance, abs(b) * 0.002))


def evaluate(challenge: Challenge, answer: str, unit: str | None = None) -> Evaluation:
    if challenge.answer_type in ("mcq", "prediction"):
        if answer not in {o.id for o in challenge.options}:
            raise InvalidAnswer("Choose one of the options.")
        correct = answer == challenge.correct_option
        match = next((m for m in challenge.misconceptions if m.match == answer), None)
        return Evaluation(correct, None if correct else match)

    value = parse_number(answer)
    if unit and unit != challenge.unit:
        if unit not in challenge.unit_choices:
            raise InvalidAnswer("That unit is not accepted for this question.")
        value = convert(value, unit, challenge.unit)
    expected = challenge.calculation.value()
    correct = value == expected if challenge.tolerance == 0 else _close(value, expected, challenge.tolerance)
    match = next(
        (
            m
            for m in challenge.misconceptions
            if isinstance(m.match, float) and _close(value, m.match, challenge.tolerance)
        ),
        None,
    )
    return Evaluation(correct, None if correct else match)
