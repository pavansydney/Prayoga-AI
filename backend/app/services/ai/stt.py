"""Sarvam Saaras speech to text.

API reference: https://docs.sarvam.ai/api-reference/speech-to-text/transcribe
Audio is forwarded to Sarvam and never written to disk or logged.
"""

import logging
from dataclasses import dataclass

from app.core.errors import AIError
from app.services.ai.client import SarvamClient
from app.services.usage import AIAction

PATH = "/speech-to-text"
logger = logging.getLogger("uvicorn.error")


@dataclass(frozen=True)
class Transcript:
    text: str
    language: str | None
    request_id: str | None


class SarvamSTTService:
    def __init__(self, client: SarvamClient):
        self.client = client

    async def dictate(self, action: AIAction, audio: bytes, language: str, seconds: float) -> Transcript:
        self.client.require_key()
        with action.call("stt", "dictate_method", "dictate") as record:
            record.audio_seconds = seconds
            response = await self.client.post(
                "/v2/dictate",
                files={"file": ("explanation.wav", audio, "audio/wav")},
                data={"language_code": language},
            )
            try:
                data = response.json()
                if not isinstance(data["text"], str):
                    raise ValueError
                return Transcript(data["text"].strip()[:600], data.get("language_code"), data.get("request_id"))
            except (ValueError, KeyError, TypeError):
                raise AIError("invalid_response", "Dictate returned an unusable draft.") from None

    async def transcribe(self, action: AIAction, audio: bytes, language: str, seconds: float) -> Transcript:
        self.client.require_key()
        model = self.client.settings.sarvam_stt_model
        with action.call("stt", "transcribe", model) as record:
            record.audio_seconds = seconds
            response = await self.client.post(
                PATH,
                files={"file": ("answer.wav", audio, "audio/wav")},
                data={"model": model, "mode": "transcribe", "language_code": language},
            )
            try:
                data = response.json()
                text = str(data["transcript"]).strip()
            except (ValueError, KeyError, TypeError):
                raise AIError("invalid_response", "Sarvam returned an unusable transcript.") from None
        logger.info(
            "Sarvam STT ok request_id=%s model=%s language=%s seconds=%.1f characters=%d",
            data.get("request_id"),
            model,
            language,
            seconds,
            len(text),
        )
        return Transcript(text[:1000], data.get("language_code"), data.get("request_id"))
