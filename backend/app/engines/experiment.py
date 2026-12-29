"""Post-solution formula exploration. No provider calls, attempts or mastery writes."""

import re
from decimal import Decimal

from app.engines.semantics import feasible
from app.engines.verified_math import compute, rounded
from app.schemas.studio import Experiment, Point

NUMBER = re.compile(r"\d+(?:\.\d+)?")


def replace_one(expression, original, new):
    matches = [m for m in NUMBER.finditer(expression) if Decimal(m.group()) == original]
    # Repeated literals may have different roles, e.g. 100 runs and per 100 balls.
    if len(matches) != 1:
        return None
    match = matches[0]
    return expression[: match.start()] + format(new, "f") + expression[match.end() :]


def experiments(params: dict) -> list[Experiment]:
    rules = params.get("rules") or {"kind": "share" if params.get("unit") == "%" else "other"}
    review = params.get("review_expression")
    if not review:  # No second expression on older saved questions.
        return []
    formula = params["expression"]
    values = params["values"]
    baseline = compute(formula, values)
    if compute(review, values) != baseline or not feasible(rules, values, baseline):
        return []
    series = []
    for index, value in enumerate(values):
        original = Decimal(str(value))
        step = max(Decimal(1).scaleb(min(0, original.normalize().as_tuple().exponent)), original / 10 // 1)
        points = []
        for offset in range(-4, 5):
            new = original + offset * step
            if new <= 0 or new > 10**7 or (offset and float(new) in values and rules["kind"] != "share"):
                continue
            left = replace_one(formula, original, new)
            right = replace_one(review, original, new)
            if not left or not right:
                break
            inputs = values.copy()
            inputs[index] = float(new)
            try:
                answer = compute(left, inputs)
                if compute(right, inputs) != answer or not feasible(rules, inputs, answer):
                    continue
            except ValueError:
                continue
            points.append(
                Point(
                    x=float(new),
                    y=float(rounded(answer)),
                    exact=answer == rounded(answer),
                    formula=left.replace("*", "×").replace("/", "÷"),
                )
            )
        if len(points) >= 3 and len({p.y for p in points}) > 1 and any(p.x == value for p in points):
            series.append(Experiment(index=index, points=points))
    return series
