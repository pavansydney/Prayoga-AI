"""Explainable weighted ranking of challenges. Optimises for learning progress, not screen time."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta

from app.content.schema import Challenge, Concept
from app.engines.scoring import ConceptMastery, RoundRecord

WEIGHTS = {"gap": 0.30, "interest": 0.25, "difficulty": 0.20, "novelty": 0.15, "revision": 0.10}
REVISION_AFTER = timedelta(days=3)


@dataclass(frozen=True)
class Recommendation:
    challenge_id: str
    score: float
    features: dict[str, float]
    reasons: list[str]


def score_challenge(
    challenge: Challenge,
    interests: set[str],
    mastery: ConceptMastery,
    history: list[RoundRecord],
    concept_history: list[RoundRecord],
    now: datetime,
) -> Recommendation:
    reasons: list[str] = []

    if mastery.knowledge_gap is not None:
        gap = max(0, mastery.knowledge_gap) / 100
        has_gap = gap >= 0.3
    elif mastery.academic_accuracy is not None and mastery.academic_accuracy >= 80:
        has_gap = challenge.context_type != "academic"
        gap = 0.8 if has_gap else 0.2
    else:
        gap = 0.5
        has_gap = mastery.failed_attempts > 0
    if has_gap:
        reasons.append("practice_gap")
    if mastery.misconceptions:
        gap = max(gap, 0.8)
        reasons.append("misconception")

    matched = interests & set(challenge.interests)
    interest = 1.0 if matched else 0.2
    if matched:
        reasons.append("interest")

    difficulty = 1 - abs(challenge.difficulty - mastery.difficulty_level) / 2

    seen_contexts = {r.context_type for r in concept_history if r.is_evidence}
    solved_contexts = {r.context_type for r in concept_history if r.independent}
    if history:
        novelty = 0.0
    elif challenge.context_type == "unfamiliar" and "familiar" in solved_contexts:
        novelty = 1.0
        reasons.append("new_context")
    elif challenge.context_type == "familiar" and "academic" in solved_contexts:
        novelty = 1.0
        reasons.append("new_context")
    else:
        novelty = 0.8 if challenge.context_type not in seen_contexts else 0.6

    revision = 0.0
    last = max((r.last_attempt_at for r in history if r.last_attempt_at), default=None)
    if last:
        revision = min((now - last).total_seconds() / (7 * 86400), 1.0)
        if now - last >= REVISION_AFTER:
            reasons.append("revision")

    if not reasons:
        reasons.append("explore")
    features = {
        "gap": gap,
        "interest": interest,
        "difficulty": difficulty,
        "novelty": novelty,
        "revision": revision,
    }
    total = sum(WEIGHTS[k] * v for k, v in features.items())
    return Recommendation(challenge.id, round(total, 4), features, reasons)


def recommend(
    challenges: Iterable[Challenge],
    concepts: dict[str, Concept],
    *,
    interests: list[str],
    grade: int,
    masteries: dict[str, ConceptMastery],
    rounds: list[RoundRecord],
    now: datetime,
    limit: int = 5,
    exclude: set[str] = frozenset(),
) -> list[Recommendation]:
    eligible = [c for c in challenges if c.min_grade <= grade and c.id not in exclude]
    by_challenge: dict[str, list[RoundRecord]] = {}
    for record in rounds:
        by_challenge.setdefault(record.challenge_id, []).append(record)

    def recently_done(challenge: Challenge) -> bool:
        return any(
            r.independent and r.last_attempt_at and now - r.last_attempt_at < REVISION_AFTER
            for r in by_challenge.get(challenge.id, [])
        )

    fresh = [c for c in eligible if not recently_done(c)]
    pool = fresh or eligible

    scored = {
        c.id: score_challenge(
            c,
            set(interests),
            masteries.get(c.concept_id) or ConceptMastery(c.concept_id),
            by_challenge.get(c.id, []),
            [r for r in rounds if r.concept_id == c.concept_id],
            now,
        )
        for c in pool
    }

    # Greedy re-ranking keeps one concept or subject from dominating a session.
    picked: list[Challenge] = []
    remaining = list(pool)
    while remaining and len(picked) < limit:

        def adjusted(c: Challenge) -> tuple[float, str]:
            same_concept = sum(p.concept_id == c.concept_id for p in picked)
            same_subject = sum(concepts[p.concept_id].subject == concepts[c.concept_id].subject for p in picked)
            return scored[c.id].score - 0.15 * same_concept - 0.04 * same_subject, c.id

        best = max(remaining, key=adjusted)
        picked.append(best)
        remaining.remove(best)
    return [scored[c.id] for c in picked]
