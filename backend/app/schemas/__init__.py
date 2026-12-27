"""API request and response models. Answer keys never appear in responses."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.content.schema import AnswerType, ContextType, Interest, Language, Subject

Goal = Literal["school-subjects", "practical-thinking", "everyday-science", "problem-solving"]


class ProfileInput(BaseModel):
    nickname: str = Field(min_length=1, max_length=30)
    language: Language = "en-IN"
    grade: int = Field(ge=5, le=10)
    interests: list[Interest] = Field(min_length=1, max_length=11)
    goals: list[Goal] = Field(default_factory=list, max_length=4)

    @field_validator("nickname")
    @classmethod
    def clean_nickname(cls, value: str) -> str:
        cleaned = " ".join(value.split())
        if not cleaned or any(ch in cleaned for ch in "<>@"):
            raise ValueError("Use a simple nickname, not an email or symbols.")
        return cleaned


class OnboardingInput(BaseModel):
    profile: ProfileInput


class ProfileOut(ProfileInput):
    id: str


class SessionOut(BaseModel):
    token: str
    profile: ProfileOut


class Named(BaseModel):
    id: str
    name: str


class OptionOut(BaseModel):
    id: str
    text: str


class SliderOut(BaseModel):
    min: float
    max: float
    step: float
    start: float


class Given(BaseModel):
    key: str
    label: str
    value: str


class ChallengeOut(BaseModel):
    setting: str | None = None
    id: str
    concept: Named
    subject: Named
    context_type: ContextType
    answer_type: AnswerType
    difficulty: int
    grade: int
    language: Language
    estimated_minutes: int
    title: str
    context: str
    question: str
    options: list[OptionOut]
    unit: str | None
    unit_choices: list[str]
    slider: SliderOut | None
    learning_objective: str
    real_world_application: str
    related: list[Named]
    hint_count: int
    hints: list[str]
    status: Literal["new", "in_progress", "solved", "revealed"]
    saved: bool
    reasons: list[str] = []
    source: Literal["curated", "ai", "template"] = "curated"
    context_key: str | None = None
    givens: list[Given] = []


class FeedOut(BaseModel):
    items: list[ChallengeOut]
    session_length: int


class AttemptInput(BaseModel):
    answer: str = Field(min_length=1, max_length=64)
    unit: str | None = Field(default=None, max_length=8)
    source: Literal["feed", "diagnostic", "scan", "challenge"] = "challenge"


class ReasoningOut(BaseModel):
    question: str
    options: list[OptionOut]


class AttemptOut(BaseModel):
    correct: bool
    feedback: str | None = None
    hints: list[str] = []
    explanation: str | None = None
    reasoning: ReasoningOut | None = None
    next_challenge_id: str | None = None


class HintOut(BaseModel):
    hints: list[str]
    hint_count: int


class RevealOut(BaseModel):
    answer: str
    explanation: str
    next_challenge_id: str | None = None


class ReasoningInput(BaseModel):
    option_id: str = Field(max_length=16)


class ReasoningResult(BaseModel):
    correct: bool
    explanation: str
    next_challenge_id: str | None = None


class ConceptOut(BaseModel):
    id: str
    name: str
    subject: Named
    learning_objective: str
    challenge_ids: list[str]
    evidence_count: int


class TextDiscoveryInput(BaseModel):
    description: str = Field(min_length=2, max_length=200)


class DemoObjectOut(BaseModel):
    id: str
    name: str
    notice: str
    concepts: list[Named]
    challenge_id: str


class MissionFieldOut(BaseModel):
    id: str
    kind: Literal["number", "text", "choice"]
    label: str
    options: list[OptionOut]


class MissionOut(BaseModel):
    id: str
    concept: Named
    difficulty: int
    estimated_minutes: int
    title: str
    objective: str
    materials: list[str]
    instructions: list[str]
    safety: str
    observations: str
    submission: str
    criteria: list[str]
    fields: list[MissionFieldOut]
    status: Literal["new", "verified", "needs_review", "self_review"]


class MissionSubmitInput(BaseModel):
    values: dict[str, str] = Field(max_length=10)


class MissionResult(BaseModel):
    status: Literal["verified", "needs_review", "self_review"]
    detail: str


class MisconceptionOut(BaseModel):
    code: str
    count: int
    feedback: str


class MasteryOut(BaseModel):
    concept: Named
    subject: Named
    academic_accuracy: int | None
    familiar_accuracy: int | None
    unfamiliar_accuracy: int | None
    practical_accuracy: int | None
    reasoning_quality: int | None
    knowledge_gap: int | None
    transfer_score: int | None
    evidence_count: int
    successful_attempts: int
    failed_attempts: int
    hint_dependency: int | None
    context_diversity: int
    difficulty_level: int
    last_practiced: datetime | None
    misconceptions: list[MisconceptionOut]
    status: Literal["no_evidence", "insufficient", "early_indicator"]
    missing: list[str]


class Overall(BaseModel):
    academic_accuracy: int | None
    practical_accuracy: int | None
    knowledge_gap: int | None
    transfer_score: int | None
    scored_concepts: int
    evidence_count: int


class DayActivity(BaseModel):
    day: date
    attempts: int
    correct: int


class GrowthOut(BaseModel):
    overall: Overall
    concepts_explored: int
    missions_completed: int
    subjects: list[Named]
    concepts: list[MasteryOut]
    weekly: list[DayActivity]
    strengths: list[Named]
    improvements: list[Named]
    recommended: list[ChallengeOut]
    recommended_missions: list[Named]


class HealthOut(BaseModel):
    status: str
    version: str
    content_mode: str
    sarvam: str
    challenges: int


class SubjectName(BaseModel):
    id: Subject
    name: str
