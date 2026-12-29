"""Growth reporting and recommendations derived from a student's recorded rounds."""

from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.content.blueprints import BLUEPRINTS
from app.content.catalog import CHALLENGE_BY_ID, CONCEPT_BY_ID, MISSION_BY_ID
from app.content.challenges import CHALLENGES
from app.content.concepts import CONCEPTS
from app.content.missions import MISSIONS
from app.engines.recommendation import Recommendation, recommend
from app.engines.scoring import ConceptMastery, RoundRecord, concept_mastery, overall_summary
from app.models import ChallengeAttempt, GeneratedChallenge, MissionSubmission, SavedDiscovery, StudentProfile, utcnow
from app.schemas import ChallengeOut, DayActivity, GrowthOut, MasteryOut, MisconceptionOut, Named, Overall
from app.services import challenges, learning, presenter

IST = timedelta(hours=5, minutes=30)
COMPLETED_MISSION_STATUSES = ("verified", "self_review")


def masteries(rounds: list[RoundRecord]) -> dict[str, ConceptMastery]:
    ids = dict.fromkeys([c.id for c in CONCEPTS] + [r.concept_id for r in rounds])
    return {key: concept_mastery(key, rounds) for key in ids}


def saved_ids(db: Session, profile_id: str) -> set[str]:
    query = select(SavedDiscovery.challenge_id).where(SavedDiscovery.profile_id == profile_id)
    return set(db.scalars(query))


def view(db: Session, profile: StudentProfile, challenge_id: str, saved: set[str], reasons=None) -> ChallengeOut:
    challenge, generated = challenges.find(db, profile.id, challenge_id)
    record = learning.latest_round(db, profile.id, challenge_id)
    return presenter.challenge_view(
        challenge, profile.language, profile.grade, record, challenge_id in saved, reasons, generated
    )


def recommendations(
    db: Session,
    profile: StudentProfile,
    rounds: list[RoundRecord],
    limit: int,
    exclude: set[str] = frozenset(),
) -> list[Recommendation]:
    return recommend(
        CHALLENGES,
        CONCEPT_BY_ID,
        interests=profile.interests,
        grade=profile.grade,
        masteries=masteries(rounds),
        rounds=rounds,
        now=utcnow(),
        limit=limit,
        exclude=exclude,
    )


def recommended_views(
    db: Session, profile: StudentProfile, rounds, limit: int, exclude: set[str] = frozenset()
) -> list[ChallengeOut]:
    saved = saved_ids(db, profile.id)
    return [
        view(db, profile, r.challenge_id, saved, r.reasons)
        for r in recommendations(db, profile, rounds, limit, exclude)
    ]


def mission_statuses(db: Session, profile_id: str) -> dict[str, str]:
    """Best status per mission: any completed submission wins over a later retry."""
    rows = db.scalars(
        select(MissionSubmission)
        .where(MissionSubmission.profile_id == profile_id)
        .order_by(MissionSubmission.created_at)
    )
    statuses: dict[str, str] = {}
    for row in rows:
        if row.mission_id in MISSION_BY_ID and statuses.get(row.mission_id) not in COMPLETED_MISSION_STATUSES:
            statuses[row.mission_id] = row.status
    return statuses


def _misconception_feedback(challenge_id: str, concept_id: str, code: str, language: str) -> str:
    if challenge_id in CHALLENGE_BY_ID:
        matches = (m for m in CHALLENGE_BY_ID[challenge_id].misconceptions if m.code == code)
    else:
        matches = (m for b in BLUEPRINTS if b.concept_id == concept_id for m in b.mistakes if m.code == code)
    found = next(matches, None)
    return found.feedback.get(language) if found else code


def mastery_view(mastery: ConceptMastery, language: str) -> MasteryOut:
    concept = presenter.concept_for(mastery.concept_id)
    data = {k: getattr(mastery, k) for k in MasteryOut.model_fields if hasattr(mastery, k)}
    data["misconceptions"] = [
        MisconceptionOut(
            code=code,
            count=count,
            feedback=_misconception_feedback(mastery.misconception_sources[code], concept.id, code, language),
        )
        for code, count in mastery.misconceptions.items()
    ]
    data["missing"] = list(mastery.missing)
    return MasteryOut(
        concept=presenter.concept_ref(concept.id, language),
        subject=presenter.subject_ref(concept.subject, language),
        **data,
    )


def weekly_activity(events: list[tuple[datetime, bool]], now: datetime) -> list[DayActivity]:
    today = (now + IST).date()
    days = [today - timedelta(days=offset) for offset in range(6, -1, -1)]
    counts = {d: [0, 0] for d in days}
    for when, correct in events:
        day = (when + IST).date()
        if day in counts:
            counts[day][0] += 1
            counts[day][1] += int(correct)
    return [DayActivity(day=d, attempts=a, correct=c) for d, (a, c) in counts.items()]


def build_growth(
    rounds: list[RoundRecord],
    events: list[tuple[datetime, bool]],
    missions_completed: int,
    language: str,
    recommended: list[ChallengeOut],
    recommended_missions: list[Named],
) -> GrowthOut:
    by_concept = masteries(rounds)
    practiced = [m for m in by_concept.values() if m.successful_attempts + m.failed_attempts > 0]
    subjects = sorted({presenter.concept_for(m.concept_id).subject for m in practiced})
    strengths = [
        m for m in practiced if (m.practical_accuracy or 0) >= 75 and m.evidence_count >= 2
    ]
    improvements = [
        m
        for m in practiced
        if (m.knowledge_gap or 0) >= 30
        or (m.practical_accuracy is not None and m.practical_accuracy < 60)
    ]
    return GrowthOut(
        overall=Overall(**overall_summary(list(by_concept.values()), rounds)),
        concepts_explored=len(practiced),
        missions_completed=missions_completed,
        subjects=[presenter.subject_ref(s, language) for s in subjects],
        concepts=[mastery_view(m, language) for m in practiced],
        weekly=weekly_activity(events, utcnow()),
        strengths=[presenter.concept_ref(m.concept_id, language) for m in strengths],
        improvements=[presenter.concept_ref(m.concept_id, language) for m in improvements],
        recommended=recommended,
        recommended_missions=recommended_missions,
    )


def suggested_missions(language: str, completed: set[str], focus: list[str]) -> list[Named]:
    open_missions = [m for m in MISSIONS if m.id not in completed]
    open_missions.sort(key=lambda m: (m.concept_id not in focus, m.difficulty, m.id))
    return [Named(id=m.id, name=m.title.get(language)) for m in open_missions[:3]]


def student_growth(db: Session, profile: StudentProfile) -> GrowthOut:
    rounds = learning.round_records(db, profile.id)
    events = [
        (a.created_at, a.is_correct)
        for a in db.scalars(select(ChallengeAttempt).where(ChallengeAttempt.profile_id == profile.id))
    ]
    completed = {
        mission_id
        for mission_id, status in mission_statuses(db, profile.id).items()
        if status in COMPLETED_MISSION_STATUSES
    }
    solved = {r.challenge_id for r in rounds if r.correct_attempts and r.reasoning_correct}
    for row in db.scalars(select(GeneratedChallenge).where(GeneratedChallenge.profile_id == profile.id)):
        if row.id in solved and row.params.get("field_mission"):
            completed.add(row.id)
    focus = [r.concept_id for r in rounds]
    return build_growth(
        rounds,
        events,
        len(completed),
        profile.language,
        recommended_views(db, profile, rounds, 3),
        suggested_missions(profile.language, completed, focus),
    )
