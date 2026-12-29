"""Conservative checks for a numerical lesson, independent of the model's calculations."""
import re

from app.engines.verified_math import compute

PERCENT = re.compile(r"%|\bpercent(?:age)?s?\b", re.I)
CHANGE = re.compile(r"\b(?:increas\w*|decreas\w*|chang\w*|growth|profit|markup|more than|less than)\b", re.I)
# "What is the winning percentage?" asks for a share even when the model leaves the unit blank.
ASKS_PERCENT = re.compile(
    r"\b(?:(?:what|find|calculate)\s+(?:is\s+)?(?:(?:the|her|his|their|your)\s+)?(?:\w+\s+){0,2}percent(?:age)?"
    r"|how many percent)\b", re.I,
)
PART_OF_WHOLE = re.compile(
    r"(?<![.\d])(\d+(?:\.\d+)?)\s+(?:\w+\s+){0,2}"
    r"(?:out of\s+(?:(?:the|its|his|her|their|a total of)\s+)?|of\s+(?:the|its|his|her|their)\s+)(\d+(?:\.\d+)?)",
    re.I,
)
# "played 50 matches and won 15 of them": the whole comes first, the part second.
WHOLE_THEN_PART = re.compile(
    r"(?<![.\d])(\d+(?:\.\d+)?)\s+(?:\w+\s+){0,3}(?:and|\.)\s+(?:\w+\s+){0,2}(\d+(?:\.\d+)?)\s+of\s+(?:them|those|these)\b",
    re.I,
)
PERCENT_CHANGE = re.compile(
    r"percent(?:age)?\s+(?:increase|decrease|change|growth)|(?:increase|decrease) in percent", re.I,
)
NUMBER_WORDS = set("""
zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen
sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred
thousand lakh million crore point and
ఒకటి రెండు మూడు నాలుగు ఐదు ఆరు ఏడు ఎనిమిది తొమ్మిది పది ఇరవై వంద
एक दो तीन चार पाँच पांच छह सात आठ नौ दस बीस सौ
""".split())

# One skill, one record: stops evidence splitting across near-identical model slugs.
CONCEPT_ALIASES = {
    "percent": "percentages", "percentage": "percentages",
    "unit-rate": "unit-rates", "unit-price": "unit-rates", "unit-pricing": "unit-rates",
    "price-per-item": "unit-rates", "price-per-unit": "unit-rates", "cost-per-unit": "unit-rates",
    "rate": "unit-rates", "rates": "unit-rates",
    "ratio": "ratios", "fraction": "fractions", "average": "averages",
}


def canonical(concept, unit=""):
    # "wicket-rate" in wickets per over is a unit rate; batting strike rate (per 100 balls) is not.
    per_one = re.search(r"\bper\b|/", unit, re.I) and not re.search(r"%|percent|100", unit, re.I)
    if per_one and concept.endswith("rate") and "strike" not in concept:
        return "unit-rates"
    return CONCEPT_ALIASES.get(concept, concept)


def descriptive(label):
    parts = re.split(r"[\s_-]+", label.strip().lower())
    return any(p not in NUMBER_WORDS and any(c.isalpha() for c in p) for p in parts)


def relation(concept, text, unit):
    percent = bool(PERCENT.search(text + " " + unit))
    if re.search(r"\bstrike[ -]rate\b", text, re.I):
        return "rate"
    if PERCENT.search(concept.replace("-", " ")) and not percent:
        return "mismatch"
    if percent and (CHANGE.search(text) or CHANGE.search(concept)):
        return "change"
    if "%" in unit or "percent" in unit.lower():
        return "share"
    # Only a "what fraction" or probability answer is limited to one; "1.5 cups left" is not.
    if "probability" in concept or re.search(r"\b(?:what|which)\s+fraction\b", text, re.I):
        return "fraction"
    return "other"


def skill_for(concept, story, question):
    """A share question filed as "percentage change" is the percentages skill."""
    words = concept.replace("-", " ")
    if PERCENT.search(words) and CHANGE.search(words) and not CHANGE.search(f"{story} {question}"):
        return "percentages"
    return concept


def part_whole_pairs(text, values, limits):
    """Index pairs [part, whole] that stay true when a learner changes one input."""
    pairs = [(values.index(a), values.index(b)) for a, b in [
        *((float(m[1]), float(m[2])) for m in PART_OF_WHOLE.finditer(text)),
        *((float(m[2]), float(m[1])) for m in WHOLE_THEN_PART.finditer(text)),
    ] if a in values and b in values]
    for item in limits:
        if len(item) == 2 and all(isinstance(i, int) and 0 <= i < len(values) for i in item):
            pairs.append((item[0], item[1]))
    # A reviewer limit that the original problem already breaks is wrong, so ignore it.
    return sorted({(a, b) for a, b in pairs if a != b and values[a] <= values[b]})


def constraints(concept, story, question, unit, values, reviewed="", limits=()):
    text = story + " " + question
    kind = relation(concept, text, unit)
    if kind == "mismatch":
        raise ValueError("a percentage lesson must ask for a percentage or use an explicit percentage")
    if kind == "change" and not CHANGE.search(text) and ASKS_PERCENT.search(question):
        kind = "share"  # a mislabelled "percentage change" must not remove the 100% cap
    if kind == "other":
        if ASKS_PERCENT.search(question):
            kind = "change" if reviewed == "change" else "share"
        elif reviewed in ("fraction", "probability", "change") or reviewed == "share" and unit.strip() in ("", "%"):
            kind = reviewed
    if kind == "share" and reviewed == "change" and CHANGE.search(question):
        kind = "change"
    percents = {float(n) for n in re.findall(r"(\d+(?:\.\d+)?)\s*(?:%|percent)", text, re.I)}
    limited = bool(re.search(r"discount|off\b|attendance|probability|win rate", text, re.I)) or not (
        kind == "change" or CHANGE.search(text)
    )
    return {
        "kind": kind,
        "bounded": [i for i, v in enumerate(values) if limited and v in percents],
        "at_most": [list(pair) for pair in part_whole_pairs(text, values, limits)],
    }


def feasible(rules, inputs, answer):
    if any(inputs[i] > 100 for i in rules.get("bounded", [])):
        return False
    if any(inputs[part] > inputs[whole] for part, whole in rules.get("at_most", [])):
        return False
    kind = rules.get("kind")
    if kind == "share":
        return answer <= 100
    if kind in ("fraction", "probability"):
        return answer <= 1
    return True


def eligible(row):
    """Exclude previously saved, misclassified lessons without deleting learner history."""
    if not row or not row.params.get("expression"):
        return True
    en = row.narratives.get("en-IN", {})
    try:
        values = row.params["values"]
        labels = en.get("labels", [])
        if len(labels) != len(values) or not all(descriptive(label) for label in labels):
            return False
        rules = row.params.get("rules") or constraints(
            row.concept_id, en["story"], en["question"], row.params.get("unit", ""), values,
        )
        return feasible(rules, values, compute(row.params["expression"], values))
    except (ValueError, IndexError, KeyError, TypeError):
        return False
