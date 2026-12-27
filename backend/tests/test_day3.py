"""Day 3 controlled inputs. No Sarvam requests."""

import pytest

from app.content.schema import Calculation, overs_to_balls
from app.engines.scoring import RoundRecord, concept_mastery
from app.engines.spoken_numbers import extract_numbers


@pytest.mark.parametrize(("formula", "args", "expected"), [
    ("run_rate_overs", (96, 12), 8),
    ("percent_rate", (100, 80), 125),
    ("discounted", (1000, 20), 800),
    ("percentage_change", (800, 1000), 25),
    ("unit_price", (280, 350, 1), 0.8),
    ("quotient", (150, 3), 50),
    ("quotient", (300, 24), 12.5),
    ("run_rate_overs", (100, 12.3), 8),
    ("successive_discount", (100, 20, 10), 72),
    ("average", (10, 20, 30, 40), 25),
], ids=[f"TC{i}" for i in range(19, 29)])
def test_day3_math(formula, args, expected):
    value = Calculation(formula=formula, args=args).value()
    assert value == expected
    if formula == "successive_discount":
        assert 100 - value == 28


def test_cricket_notation():
    assert overs_to_balls(12.3) == 75


def test_tc43():
    rounds = [
        RoundRecord("division", "unit-rates", "academic", True, attempts_count=1, correct_attempts=1),
        RoundRecord("cricket", "unit-rates", "familiar", False, attempts_count=1),
    ]
    result = concept_mastery("unit-rates", rounds)
    assert result.knowledge_gap == 100
    assert result.transfer_score is None


@pytest.mark.parametrize(("text", "expected"), [
    ("నూట ఇరవై ఐదు", [125]),
    ("ఎనిమిది పాయింట్ ఐదు", [8.5]),
    ("నా సమాధానం యాభై", [50]),
    ("One hundred and twenty-five", [125]),
    ("एक सौ पच्चीस", [125]),
    ("My answer is ఇరవై ఐదు", [25]),
    ("Eight or maybe ten", [8, 10]),
], ids=[f"TC{i:02}" for i in range(9, 16)])
def test_transcript_only(text, expected):
    assert extract_numbers(text) == expected
