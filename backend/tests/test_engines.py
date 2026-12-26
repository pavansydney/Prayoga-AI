from datetime import datetime, timedelta

from app.content.catalog import CONCEPT_BY_ID
from app.content.challenges import CHALLENGES
from app.engines.recommendation import recommend
from app.engines.scoring import RoundRecord, concept_mastery, transfer_score

NOW = datetime(2026, 1, 10, 12)


def record(challenge_id, context, correct, *, assisted=False, reasoning=None, days=1, concept="percentages"):
    when = NOW - timedelta(days=days)
    return RoundRecord(
        challenge_id=challenge_id,
        concept_id=concept,
        context_type=context,
        first_correct=correct,
        first_assisted=assisted,
        attempts_count=1,
        correct_attempts=int(bool(correct)),
        reasoning_correct=reasoning,
        started_at=when,
        last_attempt_at=when,
    )


def test_transfer_score_uses_documented_weights():
    assert transfer_score(80, 40, 100) == 72
    assert transfer_score(80, None, 100) is None


def test_no_confident_score_without_enough_evidence():
    mastery = concept_mastery("percentages", [record("percentages-f", "familiar", True, reasoning=True)])
    assert mastery.transfer_score is None
    assert mastery.status == "insufficient"
    assert {"unfamiliar", "more_attempts"} <= set(mastery.missing)
    assert concept_mastery("percentages", []).status == "no_evidence"


def test_gap_and_assisted_answers():
    mastery = concept_mastery(
        "percentages",
        [
            record("percentages-a", "academic", True),
            record("percentages-f", "familiar", True, assisted=True, reasoning=True),
            record("percentages-u", "unfamiliar", True, reasoning=False),
        ],
    )
    assert mastery.academic_accuracy == 100
    assert mastery.practical_accuracy == 50  # the hinted answer is not independent
    assert mastery.knowledge_gap == 50
    assert mastery.transfer_score == round(0.5 * 50 + 0.3 * 100 + 0.2 * 50)


def test_latest_round_replaces_older_evidence():
    mastery = concept_mastery(
        "percentages",
        [
            record("percentages-f", "familiar", False, days=5),
            record("percentages-f", "familiar", True, days=1),
        ],
    )
    assert mastery.practical_accuracy == 100 and mastery.evidence_count == 1


def recommend_for(rounds, interests, **kwargs):
    masteries = {c: concept_mastery(c, rounds) for c in CONCEPT_BY_ID}
    return recommend(
        CHALLENGES,
        CONCEPT_BY_ID,
        interests=interests,
        grade=kwargs.pop("grade", 8),
        masteries=masteries,
        rounds=rounds,
        now=NOW,
        **kwargs,
    )


def test_cold_start_follows_interests_and_diversifies():
    picks = recommend_for([], ["cricket"])
    assert len(picks) == 5
    assert "interest" in picks[0].reasons
    assert len({p.challenge_id.rsplit("-", 1)[0] for p in picks}) >= 4


def test_academic_success_leads_to_practical_challenge():
    rounds = [record("unit-rates-a", "academic", True, concept="unit-rates")]
    top = recommend_for(rounds, ["shopping"], limit=1)[0]
    assert top.challenge_id.startswith("unit-rates") and top.challenge_id != "unit-rates-a"


def test_grade_filter_and_recently_solved_filter():
    rounds = [record("unit-rates-f", "familiar", True, concept="unit-rates", days=0)]
    ids = {p.challenge_id for p in recommend_for(rounds, ["shopping"], grade=5, limit=50)}
    assert "unit-rates-f" not in ids
    assert not any(i.startswith("pythagoras") for i in ids)
