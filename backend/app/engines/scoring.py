"""Concept mastery and knowledge-transfer indicators.

These are experimental learning indicators, not validated measures. See docs/scoring-methodology.md.
"""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime, timedelta

TRANSFER_WEIGHTS = {"practical": 0.5, "unfamiliar": 0.3, "reasoning": 0.2}
MIN_EVIDENCE = 3
PRACTICAL_CONTEXTS = ("familiar", "unfamiliar")
# The same question (or the same generated story setting) counts once per window.
EVIDENCE_WINDOW = timedelta(hours=12)


@dataclass(frozen=True)
class RoundRecord:
    challenge_id: str
    concept_id: str
    context_type: str
    first_correct: bool | None
    first_assisted: bool = False
    hints_used: int = 0
    attempts_count: int = 0
    correct_attempts: int = 0
    reasoning_correct: bool | None = None
    misconceptions: tuple[str, ...] = ()
    difficulty: int = 1
    started_at: datetime = datetime.min
    last_attempt_at: datetime | None = None
    # Groups evidence; generated challenges share a key per story setting.
    evidence_key: str = ""
    context_key: str = ""
    reasoning_score: int | None = None

    @property
    def is_evidence(self) -> bool:
        return self.first_correct is not None

    @property
    def independent(self) -> bool:
        if self.evidence_key.startswith("gen:") and not self.reasoning_correct:
            return False
        return bool(self.first_correct) and not self.first_assisted and (
            self.reasoning_score is None or self.reasoning_score >= 70
        )


@dataclass(frozen=True)
class ConceptMastery:
    concept_id: str
    academic_accuracy: int | None = None
    practical_accuracy: int | None = None
    familiar_accuracy: int | None = None
    unfamiliar_accuracy: int | None = None
    reasoning_quality: int | None = None
    knowledge_gap: int | None = None
    transfer_score: int | None = None
    evidence_count: int = 0
    successful_attempts: int = 0
    failed_attempts: int = 0
    hint_dependency: int | None = None
    context_diversity: int = 0
    difficulty_level: int = 1
    last_practiced: datetime | None = None
    misconceptions: dict[str, int] = field(default_factory=dict)
    # misconception code -> challenge where it most recently appeared
    misconception_sources: dict[str, str] = field(default_factory=dict)
    status: str = "no_evidence"
    missing: tuple[str, ...] = ()


def _percent(values: Iterable[bool]) -> int | None:
    values = list(values)
    return round(100 * sum(values) / len(values)) if values else None


def latest_evidence(rounds: Iterable[RoundRecord]) -> list[RoundRecord]:
    """One evidence round per key: the latest that is at least a window after the previous one."""
    accepted: dict[str, RoundRecord] = {}
    for record in sorted(rounds, key=lambda r: r.started_at):
        if not record.is_evidence:
            continue
        key = record.evidence_key or record.challenge_id
        previous = accepted.get(key)
        if previous is None or (
            not record.evidence_key.startswith("gen:") and record.started_at - previous.started_at >= EVIDENCE_WINDOW
        ):
            accepted[key] = record
    return list(accepted.values())


def _reasoning_quality(evidence: Iterable[RoundRecord]) -> int | None:
    scores = [
        r.reasoning_score if r.reasoning_score is not None else 100 * r.reasoning_correct
        for r in evidence
        if r.reasoning_score is not None or r.reasoning_correct is not None
    ]
    return round(sum(scores) / len(scores)) if scores else None


def transfer_score(practical: int | None, unfamiliar: int | None, reasoning: int | None) -> int | None:
    if practical is None or unfamiliar is None or reasoning is None:
        return None
    w = TRANSFER_WEIGHTS
    return round(w["practical"] * practical + w["unfamiliar"] * unfamiliar + w["reasoning"] * reasoning)


def _next_difficulty(evidence: list[RoundRecord]) -> int:
    if not evidence:
        return 1
    last = max(evidence, key=lambda r: r.started_at)
    step = 1 if last.independent else (-1 if not last.first_correct else 0)
    return max(1, min(3, last.difficulty + step))


def concept_mastery(concept_id: str, rounds: Iterable[RoundRecord]) -> ConceptMastery:
    rounds = [r for r in rounds if r.concept_id == concept_id]
    evidence = latest_evidence(rounds)
    by_context = {c: [r for r in evidence if r.context_type == c] for c in ("academic", *PRACTICAL_CONTEXTS)}
    practical_rounds = by_context["familiar"] + by_context["unfamiliar"]

    academic = _percent(r.independent for r in by_context["academic"])
    practical = _percent(r.independent for r in practical_rounds)
    unfamiliar = _percent(r.independent for r in by_context["unfamiliar"])
    reasoning = _reasoning_quality(evidence)
    # One explanation must never stand in for an entire generated journey.
    generated = sorted((r for r in evidence if r.evidence_key.startswith("gen:")), key=lambda r: r.started_at)
    explained = [r for r in generated[1:] if r.independent and r.reasoning_correct and r.context_type != "academic"]
    needs_method = any(r.evidence_key.startswith("gen:") for r in evidence) and (
        len({r.context_key or r.context_type for r in explained}) < 2
        or not any(r.context_type == "unfamiliar" for r in explained)
    )

    missing = [
        name
        for name, value in (("practical", practical), ("unfamiliar", unfamiliar), ("reasoning", reasoning))
        if value is None
    ]
    if needs_method:
        missing = [name for name in missing if name != "reasoning"]
        missing.append("transfer_methods")
    if len(evidence) < MIN_EVIDENCE:
        missing.append("more_attempts")
    score = None if missing else transfer_score(practical, unfamiliar, reasoning)
    status = "no_evidence" if not evidence else ("insufficient" if score is None else "early_indicator")

    attempts = sum(r.attempts_count for r in rounds)
    correct = sum(r.correct_attempts for r in rounds)
    practiced = [r.last_attempt_at for r in rounds if r.last_attempt_at]
    # Only the current evidence counts, so a later independent success clears a mix-up.
    mixups = [(code, r.challenge_id) for r in sorted(evidence, key=lambda r: r.started_at) for code in r.misconceptions]
    return ConceptMastery(
        concept_id=concept_id,
        academic_accuracy=academic,
        practical_accuracy=practical,
        familiar_accuracy=_percent(r.independent for r in by_context["familiar"]),
        unfamiliar_accuracy=unfamiliar,
        reasoning_quality=reasoning,
        knowledge_gap=None if academic is None or practical is None else academic - practical,
        transfer_score=score,
        evidence_count=len(evidence),
        successful_attempts=correct,
        failed_attempts=attempts - correct,
        hint_dependency=_percent(r.hints_used > 0 for r in evidence),
        context_diversity=len({r.context_key or r.context_type for r in evidence}),
        difficulty_level=_next_difficulty(evidence),
        last_practiced=max(practiced) if practiced else None,
        misconceptions=dict(Counter(code for code, _ in mixups)),
        misconception_sources=dict(mixups),
        status=status,
        missing=tuple(missing) if status != "no_evidence" else (),
    )


def overall_summary(masteries: list[ConceptMastery], rounds: Iterable[RoundRecord]) -> dict:
    evidence = latest_evidence(rounds)
    scores = [m.transfer_score for m in masteries if m.transfer_score is not None]
    academic = _percent(r.independent for r in evidence if r.context_type == "academic")
    practical = _percent(r.independent for r in evidence if r.context_type in PRACTICAL_CONTEXTS)
    return {
        "academic_accuracy": academic,
        "practical_accuracy": practical,
        "knowledge_gap": None if academic is None or practical is None else academic - practical,
        "transfer_score": round(sum(scores) / len(scores)) if scores else None,
        "scored_concepts": len(scores),
        "evidence_count": len(evidence),
    }
