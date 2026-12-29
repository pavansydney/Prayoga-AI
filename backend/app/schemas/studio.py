from typing import Literal

from pydantic import BaseModel, Field

from app.content.schema import Interest, Language
from app.schemas import ChallengeOut


class AskInput(BaseModel):
    text: str = Field(min_length=2, max_length=300)


class AskOut(BaseModel):
    concept: str | None
    context: str | None
    source: Literal["ai", "rules"]
    ai_error: str | None = None


class ReceiptLine(BaseModel):
    total: float = Field(gt=0, le=100000, allow_inf_nan=False)
    count: int = Field(ge=2, le=1000)


class ReceiptRequest(ReceiptLine):
    goal: str | None = Field(default=None, min_length=2, max_length=120)


class GenerateInput(BaseModel):
    receipt: ReceiptRequest | None = None
    request: str | None = Field(default=None, min_length=2, max_length=500)
    concept: str | None = Field(default=None, min_length=1, max_length=64)
    context: str | None = Field(default=None, min_length=1, max_length=80)
    difficulty: Literal["easy", "medium", "hard"] | None = None
    language: Language | None = None
    grade: int | None = Field(default=None, ge=5, le=10)
    # Accepted for API compatibility; personalization uses the stored profile.
    subject: str | None = Field(default=None, max_length=80)
    interests: list[Interest] | None = Field(default=None, max_length=11)


class JourneyStep(BaseModel):
    challenge_id: str
    context: str
    title: str
    status: Literal["new", "tried", "solved"]
    current: bool = False
    method: Literal["independent", "assisted", "unchecked"] | None = None


class Journey(BaseModel):
    concept_id: str
    concept: str
    steps: list[JourneyStep]


class StudioChallengeOut(BaseModel):
    challenge: ChallengeOut
    journey: Journey
    ai_error: str | None = None


class TransferInput(BaseModel):
    observations: str = Field(default="", max_length=180)
    setting: str = Field(default="", max_length=80)


class EvaluateInput(BaseModel):
    answer: str | None = Field(default=None, max_length=200)
    explanation: str | None = Field(default=None, max_length=600)


class Point(BaseModel):
    x: float
    y: float
    exact: bool
    formula: str


class Experiment(BaseModel):
    index: int
    points: list[Point]


class EvaluateOut(BaseModel):
    experiments: list[Experiment] = Field(default_factory=list)
    answer_correct: bool | None
    reasoning_status: Literal[
        "verified", "partially_correct", "misconception_detected", "insufficient_evidence", "unclear"
    ]
    reasoning_score: int | None
    identified_misconception: str | None
    feedback: str
    next_action: Literal["clarify_answer", "retry_with_hint", "explain_reasoning", "transfer_challenge"]
    hint_required: bool
    answer_heard: float | None = None
    hints: list[str] = []
    explanation: str | None = None
    feedback_source: Literal["ai", "rules"] = "rules"
    ai_error: str | None = None


class TranscriptOut(BaseModel):
    transcript: str
    language: str | None
    number: float | None
    ambiguous: bool


class ServiceUsage(BaseModel):
    used: int
    limit: int


class TranslationInput(BaseModel):
    source: Language
    target: Literal["en-IN", "te-IN", "hi-IN", "ta-IN", "kn-IN", "ml-IN", "bn-IN", "mr-IN", "gu-IN", "pa-IN", "or-IN"]


class AIStatusOut(BaseModel):
    voice_agent: bool = False
    planner: bool = False
    translation: bool
    key_present: bool
    generation: bool
    voice_input: bool
    llm_model: str
    stt_model: str
    tts_model: str
    max_recording_seconds: float
    usage_last_24h: dict[str, ServiceUsage]
