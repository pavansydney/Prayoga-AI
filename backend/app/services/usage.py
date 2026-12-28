"""Credit protection: per-session and application rate limits, daily caps and de-duplication.

A reservation covers a logical provider request, including any internal HTTP retries.
The lock serializes reservations inside one server process only.
"""

import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import AIError
from app.models import ApiUsage, new_id, utcnow

SERVICE_LIMITS = {
    "voice_session": "ai_daily_voice_session_limit",
    "llm": "ai_daily_llm_limit",
    "tts": "ai_daily_tts_limit",
    "stt": "ai_daily_stt_limit",
    "translation": "ai_daily_translation_limit",
    "document": "ai_daily_document_limit",
    "document_read": "ai_daily_document_read_limit",
}

_lock = threading.Lock()
_in_flight: set[tuple] = set()


@dataclass
class UsageRecord:
    """Filled in by the provider while the call runs."""

    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    audio_seconds: float | None = None
    characters: int | None = None


@contextmanager
def single_flight(*key):
    """Reject a second identical request (for example a double tap) while the first is running."""
    with _lock:
        if key in _in_flight:
            raise AIError("in_progress", "That request is already being processed.", 409)
        _in_flight.add(key)
    try:
        yield
    finally:
        with _lock:
            _in_flight.discard(key)


def _count(db: Session, *conditions) -> int:
    return db.scalar(select(func.count()).select_from(ApiUsage).where(*conditions)) or 0


@dataclass
class AIAction:
    """One learner action, such as asking a question. It may make several provider calls."""

    db: Session
    profile_id: str
    settings: Settings
    action_id: str = field(default_factory=new_id)
    calls: int = 0

    def _check(self, service: str) -> None:
        now, s = utcnow(), self.settings
        minute_ago, day_ago = now - timedelta(minutes=1), now - timedelta(days=1)
        if self.calls == 0:
            actions = self.db.scalar(
                select(func.count(func.distinct(ApiUsage.action_id))).where(
                    ApiUsage.profile_id == self.profile_id, ApiUsage.created_at > minute_ago
                )
            )
            if actions >= s.ai_max_requests_per_minute:
                raise AIError("rate_limited", "Too many AI requests. Wait a minute.", 429, retry_after=60)
        if _count(self.db, ApiUsage.created_at > minute_ago) >= s.ai_app_requests_per_minute:
            raise AIError("rate_limited", "PRAYOGA is busy. Try again in a minute.", 429, retry_after=60)
        if _count(self.db, ApiUsage.created_at > day_ago) >= s.ai_daily_request_limit:
            raise AIError("daily_limit", "Today's AI limit is used up.", 429)
        service_limit = getattr(s, SERVICE_LIMITS[service])
        if _count(self.db, ApiUsage.created_at > day_ago, ApiUsage.service == service) >= service_limit:
            raise AIError("daily_limit", f"Today's {service} limit is used up.", 429)

    @contextmanager
    def call(self, service: str, feature: str, model: str):
        """Reserve a provider call, then record its outcome and duration."""
        with _lock:
            self._check(service)
            row = ApiUsage(
                profile_id=self.profile_id,
                action_id=self.action_id,
                service=service,
                feature=feature,
                model=model,
            )
            self.db.add(row)
            self.db.commit()
        self.calls += 1
        record, started = UsageRecord(), time.monotonic()
        try:
            yield record
            row.success = True
        except AIError as error:
            row.success, row.error_code = False, error.code
            raise
        except BaseException:
            row.success, row.error_code = False, "unexpected"
            raise
        finally:
            row.duration_ms = int((time.monotonic() - started) * 1000)
            row.prompt_tokens = record.prompt_tokens
            row.completion_tokens = record.completion_tokens
            row.audio_seconds = record.audio_seconds
            row.characters = record.characters
            self.db.commit()


def usage_today(db: Session, settings: Settings) -> dict[str, dict[str, int]]:
    """Counts only; no costs or remaining credit are known to this application."""
    day_ago = utcnow() - timedelta(days=1)
    counts = {
        service: {"used": _count(db, ApiUsage.created_at > day_ago, ApiUsage.service == service),
                  "limit": getattr(settings, attribute)}
        for service, attribute in SERVICE_LIMITS.items()
    }
    counts["total"] = {"used": _count(db, ApiUsage.created_at > day_ago), "limit": settings.ai_daily_request_limit}
    return counts
