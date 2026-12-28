from app.engines.experiment import experiments


def lab(left, right, *values):
    return experiments({"expression": left, "review_expression": right, "values": list(values)})


def test_unit_rate_direction_and_original():
    numerator, denominator = lab("96 / 12", "96/12", 96, 12)
    assert numerator.index == 0 and denominator.index == 1
    original = next(point for point in numerator.points if point.x == 96)
    assert original.y == 8 and original.exact
    assert numerator.points[-1].y > original.y > denominator.points[-1].y
    assert denominator.points[-1].formula == "96 ÷ 16"
    assert any(not point.exact for point in denominator.points)


def test_reject_coincidental_agreement_and_missing_review():
    assert lab("8 + 8", "8 * 2", 8) == []
    assert lab("8 / 2", "8 - 2", 8, 2) == []
    assert lab("8 * 2", "8 + 2 + 2 + 2 + 2", 8, 2) == []
    assert experiments({"expression": "96 / 12", "values": [96, 12]}) == []


def test_preserve_per_hundred_factor_and_cricket_notation():
    series = lab("100/80*100", "100*100/80", 100, 80)
    assert [s.index for s in series] == [1]
    assert all(p.formula.startswith("100÷") and p.formula.endswith("×100") for p in series[0].points)
    series = lab("100/overs(12.3)", "100/overs(12.3)", 100, 12.3)
    assert next(p.y for p in series[1].points if p.x == 12.3) == 8


def test_only_valid_steps_in_non_linear_formula():
    series = lab("20/(10-8)", "20/(10-8)", 20, 10, 8)
    assert all(p.x > 8 for p in series[1].points)
    assert all(p.x < 10 for p in series[2].points)
