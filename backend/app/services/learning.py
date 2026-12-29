"""Learning rounds: attempts, hints, reveals and reasoning checks, scoped to one student profile."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.content.catalog import CHALLENGE_BY_ID
from app.content.schema import Challenge
from app.engines.evaluation import Evaluation, evaluate
from app.engines.scoring import EVIDENCE_WINDOW, RoundRecord
from app.engines.semantics import eligible
from app.models import ChallengeAttempt, ChallengeRound, GeneratedChallenge, utcnow

# A resolved challenge only counts as new evidence again after this gap (spaced revision).
NEW_ROUND_AFTER = EVIDENCE_WINDOW


class LearningStateError(Exception):
    pass


def latest_round(db: Session, profile_id: str, challenge_id: str) -> ChallengeRound | None:
    return db.scalar(
        select(ChallengeRound)
        .where(ChallengeRound.profile_id == profile_id, ChallengeRound.challenge_id == challenge_id)
        .order_by(ChallengeRound.created_at.desc())
        .limit(1)
    )


def is_stale(record: ChallengeRound) -> bool:
    resolved = record.solved_at or record.revealed_at
    return resolved is not None and utcnow() - resolved >= NEW_ROUND_AFTER


def current_round(db: Session, profile_id: str, challenge: Challenge) -> ChallengeRound:
    record = latest_round(db, profile_id, challenge.id)
    if record is None or is_stale(record):
        record = ChallengeRound(
            profile_id=profile_id,
            challenge_id=challenge.id,
            concept_id=challenge.concept_id,
            context_type=challenge.context_type,
            attempts_count=0,
            hints_used=0,
            first_assisted=False,
        )
        db.add(record)
        db.flush()
    return record


def submit_attempt(
    db: Session, profile_id: str, challenge: Challenge, answer: str, unit: str | None, source: str
) -> tuple[ChallengeRound, Evaluation]:
    result = evaluate(challenge, answer, unit)
    record = current_round(db, profile_id, challenge)
    now = utcnow()

    if record.attempts_count == 0 and record.revealed_at is None:
        record.first_correct = result.correct
        record.first_assisted = record.hints_used > 0
    record.attempts_count += 1
    record.last_attempt_at = now
    if result.correct and record.solved_at is None:
        record.solved_at = now
    elif not result.correct:
        if challenge.answer_type == "prediction":
            record.revealed_at = record.revealed_at or now
        elif record.solved_at is None:
            record.hints_used = min(record.hints_used + 1, len(challenge.hints))

    db.add(
        ChallengeAttempt(
            profile_id=profile_id,
            round_id=record.id,
            challenge_id=challenge.id,
            answer=str(answer)[:64],
            is_correct=result.correct,
            misconception=result.misconception.code if result.misconception else None,
            source=source,
        )
    )
    db.commit()
    return record, result


def use_hint(db: Session, profile_id: str, challenge: Challenge) -> ChallengeRound:
    record = current_round(db, profile_id, challenge)
    record.hints_used = min(record.hints_used + 1, len(challenge.hints))
    db.commit()
    return record


def reveal(db: Session, profile_id: str, challenge: Challenge) -> ChallengeRound:
    record = current_round(db, profile_id, challenge)
    record.revealed_at = record.revealed_at or utcnow()
    db.commit()
    return record


def reasoning_pending(challenge: Challenge, record: ChallengeRound) -> bool:
    """A reasoning check is offered once, only if the student solved it before seeing the answer."""
    return (
        challenge.reasoning is not None
        and record.solved_at is not None
        and record.reasoning_correct is None
        and (record.revealed_at is None or record.revealed_at > record.solved_at)
    )


def answer_reasoning(db: Session, profile_id: str, challenge: Challenge, option_id: str) -> bool:
    record = latest_round(db, profile_id, challenge.id)
    if record is None or not reasoning_pending(challenge, record):
        raise LearningStateError("There is no reasoning question to answer for this challenge right now.")
    if option_id not in {o.id for o in challenge.reasoning.options}:
        raise LearningStateError("Choose one of the options.")
    record.reasoning_correct = option_id == challenge.reasoning.correct
    record.last_attempt_at = utcnow()
    db.commit()
    return record.reasoning_correct


def record_reasoning(
    db: Session, record: ChallengeRound, status: str, score: int | None, explanation: str
) -> None:
    """Store the first judged explanation of a solved round, unless the answer was seen first."""
    if (
        not explanation
        or score is None
        or record.solved_at is None
        or record.reasoning_score is not None
        or record.reasoning_correct is not None
        or record.revealed_at is not None
    ):
        return
    record.reasoning_score = score
    record.reasoning_correct = status == "verified"
    db.commit()


def round_records(db: Session, profile_id: str) -> list[RoundRecord]:
    attempts: dict[str, list[ChallengeAttempt]] = {}
    for attempt in db.scalars(select(ChallengeAttempt).where(ChallengeAttempt.profile_id == profile_id)):
        attempts.setdefault(attempt.round_id, []).append(attempt)

    generated = {
        g.id: g
        for g in db.scalars(select(GeneratedChallenge).where(GeneratedChallenge.profile_id == profile_id))
    }
    records = []
    for row in db.scalars(select(ChallengeRound).where(ChallengeRound.profile_id == profile_id)):
        challenge = CHALLENGE_BY_ID.get(row.challenge_id)
        ai = generated.get(row.challenge_id)
        if challenge is None and (ai is None or not eligible(ai)):
            continue
        own = attempts.get(row.id, [])
        records.append(
            RoundRecord(
                challenge_id=row.challenge_id,
                concept_id=row.concept_id,
                context_type=row.context_type,
                first_correct=(
                    False if ai and row.revealed_at and row.first_correct is None else row.first_correct
                ),
                first_assisted=row.first_assisted or bool(ai and (row.revealed_at or row.hints_used)),
                hints_used=row.hints_used,
                attempts_count=row.attempts_count,
                correct_attempts=sum(a.is_correct for a in own),
                reasoning_correct=row.reasoning_correct,
                reasoning_score=row.reasoning_score,
                misconceptions=tuple(a.misconception for a in own if a.misconception),
                difficulty=challenge.difficulty if challenge else ai.difficulty,
                started_at=row.created_at,
                last_attempt_at=row.last_attempt_at,
                context_key=ai.context_key if ai else "",
                evidence_key=f"gen:{ai.concept_id}:{ai.context_key}" if ai else "",
            )
        )
    return records
