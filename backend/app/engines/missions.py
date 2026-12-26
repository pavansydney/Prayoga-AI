"""Deterministic verification of practical mission submissions."""

import math

from app.content.schema import Mission, T, Text
from app.engines.evaluation import InvalidAnswer, parse_number

VERIFIED = "verified"
NEEDS_REVIEW = "needs_review"
SELF_REVIEW = "self_review"


def _within(value: float, expected: float, fraction: float) -> bool:
    return math.isclose(value, expected, rel_tol=fraction, abs_tol=0.01)


def _diagonal(v: dict) -> tuple[bool, Text]:
    expected = math.hypot(v["width"], v["height"])
    shown = f"{expected:.1f} cm"
    return _within(v["diagonal"], expected, 0.05), T(
        f"Pythagoras predicts {shown}.",
        f"పైథాగరస్ అంచనా {shown}.",
        f"पाइथागोरस का अनुमान {shown} है।",
    )


def _better_value(v: dict) -> tuple[bool, Text]:
    a, b = v["price_a"] / v["qty_a"], v["price_b"] / v["qty_b"]
    expected = "same" if math.isclose(a, b, rel_tol=0.005) else ("a" if a < b else "b")
    detail = f"A ₹{a:.3f} · B ₹{b:.3f}"
    return v["choice"] == expected, T(
        f"Price per unit: {detail}.",
        f"యూనిట్ ధర: {detail}.",
        f"प्रति इकाई कीमत: {detail}।",
    )


def _pi_ratio(v: dict) -> tuple[bool, Text]:
    ratio = v["circumference"] / v["diameter"]
    return _within(ratio, math.pi, 0.08), T(
        f"Your ratio is {ratio:.2f}; π is about 3.14.",
        f"మీ నిష్పత్తి {ratio:.2f}; π సుమారు 3.14.",
        f"आपका अनुपात {ratio:.2f} है; π लगभग 3.14 है।",
    )


def _discount(v: dict) -> tuple[bool, Text]:
    if v["discount"] > 100:
        raise InvalidAnswer("A discount cannot exceed 100%.")
    expected = v["price"] * (100 - v["discount"]) / 100
    return math.isclose(v["final"], expected, abs_tol=0.5), T(
        f"The final price works out to ₹{expected:.2f}.",
        f"చివరి ధర ₹{expected:.2f}.",
        f"अंतिम कीमत ₹{expected:.2f} होती है।",
    )


def _per_minute(v: dict) -> tuple[bool, Text]:
    expected = v["count"] * 4
    return math.isclose(v["per_minute"], expected, abs_tol=0.5), T(
        f"{v['count']:g} × 4 = {expected:g} per minute.",
        f"{v['count']:g} × 4 = నిమిషానికి {expected:g}.",
        f"{v['count']:g} × 4 = प्रति मिनट {expected:g}।",
    )


VERIFIERS = {
    "diagonal": _diagonal,
    "better_value": _better_value,
    "pi_ratio": _pi_ratio,
    "discount": _discount,
    "per_minute": _per_minute,
}


def parse_values(mission: Mission, raw: dict[str, str]) -> dict:
    values = {}
    for field in mission.fields:
        value = str(raw.get(field.id, "")).strip()
        if not value:
            raise InvalidAnswer("Fill in every field.")
        if field.kind == "number":
            number = parse_number(value)
            if number <= 0:
                raise InvalidAnswer("Measurements and prices must be greater than zero.")
            values[field.id] = number
        elif field.kind == "choice":
            if value not in {o.id for o in field.options}:
                raise InvalidAnswer("Choose one of the options.")
            values[field.id] = value
        else:
            if len(value) < 10 or len(value) > 500:
                raise InvalidAnswer("Write between 10 and 500 characters.")
            values[field.id] = value
    return values


def verify(mission: Mission, values: dict) -> tuple[str, Text]:
    if mission.verifier == "self_review":
        return SELF_REVIEW, T(
            "Saved. Check your note against the criteria below.",
            "సేవ్ అయింది. కింది ప్రమాణాలతో మీ రాతను పోల్చండి.",
            "सेव हो गया। अपनी बात को नीचे के मानदंडों से मिलाएँ।",
        )
    ok, detail = VERIFIERS[mission.verifier](values)
    return (VERIFIED if ok else NEEDS_REVIEW), detail
