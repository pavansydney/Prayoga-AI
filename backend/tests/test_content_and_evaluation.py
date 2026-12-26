import pytest
from pydantic import ValidationError

from app.content.catalog import CHALLENGE_BY_ID
from app.content.challenges import CHALLENGES
from app.content.schema import Challenge
from app.engines.evaluation import InvalidAnswer, evaluate
from app.engines.units import convert

# Independently worked answers; guards against a wrong formula or argument.
EXPECTED = {
    "unit-rates-a": 25, "unit-rates-f": 80, "unit-rates-u": 7, "unit-rates-scoreboard": 8,
    "unit-rates-bottle": 8, "unit-rates-milk": 66, "percentages-a": 90, "percentages-f": 720,
    "percentages-u": 150, "speed-time-a": 50, "speed-time-f": 20, "speed-time-u": 1020,
    "pythagoras-a": 10, "pythagoras-f": 5, "pythagoras-u": 20, "circle-area-a": 154,
    "circle-area-u": 4, "circle-area-wheel": 100, "rotation-a": 2, "rotation-f": 100,
    "rotation-u": 76, "electrical-energy-a": 0.5, "electrical-energy-f": 8,
    "electrical-energy-u": 72, "light-shadows-f": 12,
}


def test_every_numeric_answer_matches_hand_calculation():
    numeric = {c.id: c.calculation.value() for c in CHALLENGES if c.calculation}
    assert numeric == pytest.approx(EXPECTED)


def test_every_concept_has_evidence_contexts_for_transfer_scoring():
    by_concept: dict[str, set[str]] = {}
    for c in CHALLENGES:
        by_concept.setdefault(c.concept_id, set()).add(c.context_type)
    assert all(v == {"academic", "familiar", "unfamiliar"} for v in by_concept.values())
    assert len(CHALLENGES) >= 20
    assert all(c.reasoning for c in CHALLENGES if c.context_type != "academic")


@pytest.mark.parametrize(
    "change",
    [
        {"correct_option": "zzz", "answer_type": "mcq"},
        {"calculation": None},
        {"hints": []},
        {"answer_type": "essay"},
    ],
)
def test_malformed_challenge_is_rejected(change):
    """The same validation will guard AI-generated challenges."""
    data = CHALLENGE_BY_ID["unit-rates-f"].model_dump() | change
    with pytest.raises(ValidationError):
        Challenge.model_validate(data)


@pytest.mark.parametrize("answer", ["80", " ₹80 ", "80.00", "८०", "౮౦"])
def test_numeric_answers_accept_common_formats(answer):
    assert evaluate(CHALLENGE_BY_ID["unit-rates-f"], answer).correct


@pytest.mark.parametrize("answer", ["eighty", "nan", "inf", "__import__('os')"])
def test_non_numbers_are_rejected_not_executed(answer):
    with pytest.raises(InvalidAnswer):
        evaluate(CHALLENGE_BY_ID["unit-rates-f"], answer)


def test_unit_choice_is_converted_before_checking():
    thunder = CHALLENGE_BY_ID["speed-time-u"]
    assert evaluate(thunder, "1.02", "km").correct
    assert not evaluate(thunder, "1.02", "m").correct
    with pytest.raises(InvalidAnswer):
        evaluate(thunder, "1", "h")


def test_unit_conversion():
    assert convert(2, "L", "ml") == 2000
    assert convert(500, "Wh", "kWh") == 0.5
    with pytest.raises(ValueError):
        convert(1, "m", "s")


def test_known_wrong_answer_maps_to_misconception():
    result = evaluate(CHALLENGE_BY_ID["percentages-f"], "700")
    assert not result.correct and result.misconception.code == "added-percentages"
    assert evaluate(CHALLENGE_BY_ID["speed-time-f"], "0.33").misconception.code == "forgot-unit-conversion"
