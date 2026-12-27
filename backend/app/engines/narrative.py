"""Deterministic checks on model-written word problems and feedback."""

import re
import unicodedata

NUMBER = re.compile(r"\d+(?:,\d{2,3})*(?:\.\d+)?")
SCRIPTS = {"te-IN": "TELUGU", "hi-IN": "DEVANAGARI", "en-IN": "LATIN"}
FORBIDDEN = re.compile(r"(?i)https?://|www\.|<[a-z/]|\b(knife|fire|flame|stove|road crossing|electric shock)\b")


def ascii_digits(text: str) -> str:
    return "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in text)


def numbers_in(text: str) -> list[float]:
    return [float(m.replace(",", "")) for m in NUMBER.findall(ascii_digits(text))]


def script_share(text: str, language: str) -> float:
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    wanted = SCRIPTS[language]
    return sum(wanted in unicodedata.name(c, "") for c in letters) / len(letters)


def contains_number(text: str, value: float) -> bool:
    return any(abs(n - value) < 1e-6 for n in numbers_in(text))


def narrative_problems(
    fields: dict[str, str], language: str, quantities: set[float], allowed: set[float], answer: float
) -> list[str]:
    """Return reasons to reject a retelling. An empty list means it passed."""
    problems = []
    limits = {"title": 90, "story": 360, "question": 240, "hint1": 260, "hint2": 260}
    for name, limit in limits.items():
        value = fields.get(name, "").strip()
        if not value or len(value) > limit:
            problems.append(f"{name}: empty or too long")
        elif FORBIDDEN.search(value):
            problems.append(f"{name}: unsafe content")
    body = f"{fields.get('story', '')} {fields.get('question', '')}"
    stated = set(numbers_in(body))
    missing = quantities - stated
    extra = stated - quantities - allowed
    if missing:
        problems.append(f"quantities missing: {sorted(missing)}")
    if extra:
        problems.append(f"unexpected numbers: {sorted(extra)}")
    every = " ".join(fields.get(k, "") for k in limits)
    if answer not in quantities | allowed and contains_number(every, answer):
        problems.append("answer is revealed")
    if set(numbers_in(f"{fields.get('title', '')} {fields.get('hint1', '')} {fields.get('hint2', '')}")) - (
        quantities | allowed
    ):
        problems.append("title or hints introduce numbers")
    if language != "en-IN" and script_share(body, language) < 0.6:
        problems.append("wrong script")
    if language == "en-IN" and script_share(body, language) < 0.9:
        problems.append("wrong script")
    return problems
