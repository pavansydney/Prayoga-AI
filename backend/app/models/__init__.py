"""Database models. Learning content lives in app/content; only student state is persisted."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import JSON, ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def new_id() -> str:
    return str(uuid.uuid4())


class Base(DeclarativeBase):
    pass


class Timestamped:
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)


class User(Timestamped, Base):
    __tablename__ = "users"

    token_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    is_demo: Mapped[bool] = mapped_column(default=False)

    profile: Mapped["StudentProfile"] = relationship(back_populates="user", cascade="all, delete-orphan")


class StudentProfile(Timestamped, Base):
    __tablename__ = "student_profiles"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    nickname: Mapped[str] = mapped_column(String(30))
    language: Mapped[str] = mapped_column(String(10))
    grade: Mapped[int]
    interests: Mapped[list[str]] = mapped_column(JSON, default=list)
    goals: Mapped[list[str]] = mapped_column(JSON, default=list)

    user: Mapped[User] = relationship(back_populates="profile")


class ProfileOwned(Timestamped):
    profile_id: Mapped[str] = mapped_column(
        ForeignKey("student_profiles.id", ondelete="CASCADE"), index=True
    )


class ChallengeRound(ProfileOwned, Base):
    """One learning round for a challenge; the first submission of a round is mastery evidence."""

    __tablename__ = "challenge_rounds"
    __table_args__ = (Index("ix_rounds_profile_challenge", "profile_id", "challenge_id"),)

    challenge_id: Mapped[str] = mapped_column(String(64))
    concept_id: Mapped[str] = mapped_column(String(64))
    context_type: Mapped[str] = mapped_column(String(16))
    attempts_count: Mapped[int] = mapped_column(default=0)
    hints_used: Mapped[int] = mapped_column(default=0)
    first_correct: Mapped[bool | None]
    first_assisted: Mapped[bool] = mapped_column(default=False)
    reasoning_correct: Mapped[bool | None]
    solved_at: Mapped[datetime | None]
    revealed_at: Mapped[datetime | None]
    last_attempt_at: Mapped[datetime | None]
    reasoning_score: Mapped[int | None]
    # Last tutor feedback, kept so it can be read aloud.
    feedback: Mapped[str | None] = mapped_column(String(600))
    feedback_language: Mapped[str | None] = mapped_column(String(10))


class ChallengeAttempt(ProfileOwned, Base):
    __tablename__ = "challenge_attempts"

    round_id: Mapped[str] = mapped_column(ForeignKey("challenge_rounds.id", ondelete="CASCADE"), index=True)
    challenge_id: Mapped[str] = mapped_column(String(64))
    answer: Mapped[str] = mapped_column(String(64))
    is_correct: Mapped[bool]
    misconception: Mapped[str | None] = mapped_column(String(64))
    source: Mapped[str] = mapped_column(String(16), default="feed")


class SavedDiscovery(ProfileOwned, Base):
    __tablename__ = "saved_discoveries"
    __table_args__ = (UniqueConstraint("profile_id", "challenge_id"),)

    challenge_id: Mapped[str] = mapped_column(String(64))


class MissionSubmission(ProfileOwned, Base):
    __tablename__ = "mission_submissions"

    mission_id: Mapped[str] = mapped_column(String(64), index=True)
    values: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(16))


class GeneratedChallenge(ProfileOwned, Base):
    """A personalized challenge. Numbers and answer are server-computed from a blueprint."""

    __tablename__ = "generated_challenges"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    scene_id: Mapped[str] = mapped_column(String(32))
    concept_id: Mapped[str] = mapped_column(String(64))
    context_key: Mapped[str] = mapped_column(String(16))
    context_type: Mapped[str] = mapped_column(String(16))
    difficulty: Mapped[int]
    params: Mapped[dict] = mapped_column(JSON)
    # language -> validated LLM narrative; other languages fall back to the blueprint template.
    narratives: Mapped[dict] = mapped_column(JSON, default=dict)


class ApiUsage(Timestamped, Base):
    """Ledger of provider calls. Never stores prompts, transcripts or audio."""

    __tablename__ = "api_usage"
    __table_args__ = (Index("ix_usage_created", "created_at"),)

    profile_id: Mapped[str] = mapped_column(String(36), index=True)
    action_id: Mapped[str] = mapped_column(String(36))
    provider: Mapped[str] = mapped_column(String(16), default="sarvam")
    service: Mapped[str] = mapped_column(String(16))
    feature: Mapped[str] = mapped_column(String(32))
    model: Mapped[str] = mapped_column(String(64))
    duration_ms: Mapped[int | None]
    success: Mapped[bool | None]
    error_code: Mapped[str | None] = mapped_column(String(32))
    prompt_tokens: Mapped[int | None]
    completion_tokens: Mapped[int | None]
    audio_seconds: Mapped[float | None]
    characters: Mapped[int | None]
