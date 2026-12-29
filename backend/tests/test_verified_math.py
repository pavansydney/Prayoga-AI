from fractions import Fraction

import pytest

from app.engines.semantics import canonical, constraints, feasible, skill_for
from app.engines.verified_math import compute, rounded
from app.models import GeneratedChallenge
from app.services.studio.generator import Problem, Review, solve, validate, verify_units


@pytest.mark.parametrize(("expression", "inputs", "expected"), [
    ("96/12", [96, 12], 8),
    ("100/80*100", [100, 80], 125),
    ("1000*(1-20/100)", [1000, 20], 800),
    ("(1000-800)/800*100", [800, 1000], 25),
    ("280/350", [280, 350], Fraction(4, 5)),
    ("150/3", [150, 3], 50),
    ("300/24", [300, 24], Fraction(25, 2)),
    ("100/overs(12.3)", [100, 12.3], 8),
    ("100*(1-(1-20/100)*(1-10/100))", [20, 10], 28),
    ("(10+20+30+40)/4", [10, 20, 30, 40], 25),
    ("sqrt(9*9+12*12)", [9, 12], 15),
])
def test_math(expression, inputs, expected):
    assert compute(expression, inputs) == expected


@pytest.mark.parametrize("expression", [
    "9 / (12-12)", "9*12+89", "9", "9**12", "9%12", "sqrt(9+12)", "9/overs(12.6)",
    "9//12", "exec(9+12)", "9+12.real", "9+12e999", "9+12" + "+1"*100,
])
def test_reject_invalid_arithmetic(expression):
    with pytest.raises(ValueError):
        compute(expression, [9, 12])


@pytest.mark.parametrize("units", [["over", "run"], ["over", "over"]])
def test_agreeing_solutions_cannot_mix_runs_and_overs(units):
    problem = Problem(concept="percentage", context="cricket", academic=False,
                      story="They played 20 overs and scored 45 runs.",
                      question="What percentage of his overs did he bowl?", unit="%", expression="45/20*100")
    review = Review(input_units=units, expression=problem.expression, valid=True)
    with pytest.raises(ValueError):
        verify_units(problem, [20, 45], review)
    with pytest.raises(ValueError):
        solve("45/overs(20)*100", [20, 45], problem)


def test_batting_strike_rate_can_exceed_a_hundred():
    problem = Problem(concept="strike-rate", context="cricket", academic=False,
                      story="He scored 100 runs in 80 balls.", question="What was his strike rate?",
                      unit="runs per 100 balls", expression="100/80*100")
    review = Review(input_units=["run", "ball"], expression=problem.expression, valid=True)
    verify_units(problem, [100, 80], review)
    problem.expression = "80/100*100"
    with pytest.raises(ValueError):
        verify_units(problem, [100, 80], review)


def test_cricket_and_rounding():
    problem = Problem(concept="rate", context="cricket", academic=False, story="100 runs in 12.3 overs.",
                      question="Run rate?", unit="runs/over", expression="100/12.3")
    with pytest.raises(ValueError):
        solve(problem.expression, [100, 12.3], problem)
    assert solve("100/overs(12.3)", [100, 12.3], problem) == 8
    assert rounded(compute("201/200", [201, 200])) == Fraction(101, 100)


def test_equivalent_skill_ids_share_one_record():
    problem = Problem(concept="unit-pricing", context="shopping", academic=False,
                      story="Six pens cost 90 rupees.", question="What does one pen cost?",
                      unit="rupees", expression="90/6")
    assert validate(problem.model_copy(update={"story": "6 pens cost 90 rupees."}), {}, [], None)[0] == "unit-rates"
    kept = validate(problem.model_copy(update={"story": "6 pens cost 90 rupees."}),
                    {"concept": "unit-rate"}, [], None)[0]
    assert kept == "unit-rate"


@pytest.mark.parametrize(("concept", "unit", "expected"), [
    ("rate", "wickets per over", "unit-rates"),
    ("wicket-taking-rate", "wickets/over", "unit-rates"),
    ("strike-rate", "runs per 100 balls", "strike-rate"),
    ("interest-rate", "%", "interest-rate"),
])
def test_rates_per_one_unit_share_the_unit_rate_skill(concept, unit, expected):
    assert canonical(concept, unit) == expected


def test_win_percentage_mislabelled_as_change_keeps_the_cap_and_skill():
    story, question = "A team played 50 matches and won 15 of them.", "What percentage of matches did the team win?"
    assert skill_for("percentage-change", story, question) == "percentages"
    rules = constraints("percentage-change", story, question, "%", [50.0, 15.0])
    assert rules["kind"] == "share" and rules["at_most"] == [[1, 0]]
    assert skill_for("percentage-increase", "It grew from 40 to 50.", "What is the percentage increase?") == (
        "percentage-increase")


def test_percentage_increase_can_exceed_a_hundred():
    rules = constraints("percentage-increase", "A plant was 20 cm and grew to 50 cm.",
                        "What is the percentage increase?", "%", [20.0, 50.0])
    assert rules["kind"] == "change" and feasible(rules, [20.0, 50.0], Fraction(150))


def test_repeated_scenario_is_rejected_even_with_new_numbers_and_context():
    previous = GeneratedChallenge(
        context_key="cricket",
        params={"values": [96, 12]},
        narratives={"en-IN": {"story": "A group shared 96 items among 12 people.",
                              "question": "How many per person?"}},
    )
    problem = Problem(
        concept="division", context="shopping", academic=False,
        story="A group shared 84 items among 7 people.", question="How many per person?",
        unit="items", expression="84/7",
    )
    with pytest.raises(ValueError, match="not only the numbers"):
        validate(problem, {}, [previous], None)
