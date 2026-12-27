"""Sarvam AI text-to-speech (Bulbul).

API reference: https://docs.sarvam.ai/api-reference/text-to-speech/convert

There is deliberately no mock or browser-voice fallback: if Sarvam cannot produce the audio,
the caller gets a SpeechError that says why.
"""

import base64
import binascii
import logging
import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass

import httpx

from app.core.config import Settings
from app.core.errors import AIError

TTS_URL = "https://api.sarvam.ai/text-to-speech"
MODEL = "bulbul:v4-flash"
# Speakers are model-specific. These are bulbul:v4-flash personas for each app language.
SPEAKERS = {
    "te-IN": "kavitha_te_narration",
    "hi-IN": "ritu_hi_edtech",
    "en-IN": "ritu_en_edtech",
}
TIMEOUT = httpx.Timeout(8.0, connect=4.0)
# Slightly brisk so the demo question fits a short recording (documented range 0.5 to 2.0).
PACE = 1.15
MAX_ATTEMPTS = 2
CACHE_SIZE = 128

logger = logging.getLogger("uvicorn.error")

_cache: OrderedDict[tuple[str, str], tuple[bytes, str | None]] = OrderedDict()
_cache_lock = threading.Lock()


class SpeechError(AIError):
    def __init__(self, code: str, message: str, status_code: int, request_id: str | None = None):
        super().__init__(code, message, status_code, request_id)


@dataclass(frozen=True)
class Speech:
    audio: bytes
    request_id: str | None
    cached: bool = False


def clear_cache() -> None:
    with _cache_lock:
        _cache.clear()


def _error_for(response: httpx.Response) -> tuple[str, str, int]:
    status = response.status_code
    if status in (401, 403):
        return "invalid_key", "Sarvam rejected the API key.", 502
    if status == 402:
        return "no_credits", "The Sarvam account has no credits left.", 502
    if status == 429:
        return "rate_limited", "Sarvam rate limit reached. Try again shortly.", 429
    if status in (400, 422):
        return "rejected", "Sarvam rejected the text-to-speech request.", 502
    return "upstream_error", f"Sarvam returned HTTP {status}.", 502


class SarvamTextToSpeechService:
    def __init__(
        self,
        api_key: str,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
        model: str = MODEL,
    ):
        self._api_key = api_key.strip()
        self._transport = transport
        self._sleep = sleep
        self.model = model

    def require_key(self) -> None:
        if not self._api_key:
            raise SpeechError(
                "not_configured", "SARVAM_API_KEY is not set. Add it to backend/.env.", 503
            )
        if not self._api_key.isascii():
            raise SpeechError("invalid_key", "SARVAM_API_KEY contains unexpected characters.", 502)

    def is_cached(self, text: str, language: str) -> bool:
        with _cache_lock:
            return (language, text) in _cache

    def synthesize(self, text: str, language: str) -> Speech:
        self.require_key()
        key = (language, text)
        with _cache_lock:
            if key in _cache:
                _cache.move_to_end(key)
                audio, request_id = _cache[key]
                return Speech(audio, request_id, cached=True)

        speech = self._request(text, language)
        with _cache_lock:
            _cache[key] = (speech.audio, speech.request_id)
            while len(_cache) > CACHE_SIZE:
                _cache.popitem(last=False)
        return speech

    def _request(self, text: str, language: str) -> Speech:
        payload = {
            "text": text,
            "language_code": language,
            "model": self.model,
            "speaker": SPEAKERS[language],
            "pace": PACE,
            "output_audio_codec": "mp3",
            # Reads numbers, currency and units naturally.
            "enable_preprocessing": True,
        }
        headers = {"api-subscription-key": self._api_key}

        with httpx.Client(timeout=TIMEOUT, transport=self._transport) as client:
            for attempt in range(1, MAX_ATTEMPTS + 1):
                can_retry = attempt < MAX_ATTEMPTS
                try:
                    response = client.post(TTS_URL, json=payload, headers=headers)
                except (httpx.ConnectError, httpx.ConnectTimeout) as error:
                    if can_retry:
                        self._sleep(0.5)
                        continue
                    logger.warning("Sarvam TTS unreachable: %s", type(error).__name__)
                    raise SpeechError("unreachable", "Could not connect to Sarvam.", 502) from None
                except httpx.TimeoutException:
                    logger.warning("Sarvam TTS timed out")
                    raise SpeechError("timeout", "Sarvam took too long to respond.", 504) from None
                except httpx.HTTPError as error:
                    logger.warning("Sarvam TTS request failed: %s", type(error).__name__)
                    raise SpeechError("unreachable", "The request to Sarvam failed.", 502) from None

                if response.status_code == 200:
                    return self._parse(response, language, len(text))
                if response.status_code in (429, 500, 502, 503) and can_retry:
                    self._sleep(1.0)
                    continue
                raise self._failure(response)
        raise AssertionError("unreachable")

    def _failure(self, response: httpx.Response) -> SpeechError:
        try:
            detail = response.json()["error"]
            upstream = f"{detail.get('code')}: {detail.get('message')}"
            request_id = detail.get("request_id")
        except (ValueError, KeyError, TypeError, AttributeError):
            upstream, request_id = "unreadable error body", None
        logger.warning(
            "Sarvam TTS failed status=%s request_id=%s %s",
            response.status_code,
            request_id,
            upstream.replace(self._api_key, "***")[:300],
        )
        return SpeechError(*_error_for(response), request_id=request_id)

    def _parse(self, response: httpx.Response, language: str, characters: int) -> Speech:
        try:
            data = response.json()
            audio = b"".join(base64.b64decode(chunk, validate=True) for chunk in data["audios"])
            request_id = data.get("request_id")
        except (ValueError, KeyError, TypeError, AttributeError, binascii.Error):
            audio = b""
        if not audio:
            raise SpeechError("upstream_error", "Sarvam returned no usable audio.", 502)
        logger.info(
            "Sarvam TTS ok request_id=%s model=%s language=%s characters=%d bytes=%d",
            request_id,
            self.model,
            language,
            characters,
            len(audio),
        )
        return Speech(audio, request_id)


def get_tts_service() -> SarvamTextToSpeechService:
    # Settings are re-read per request, so editing backend/.env needs no restart.
    settings = Settings()
    return SarvamTextToSpeechService(
        settings.sarvam_api_key.get_secret_value(), model=settings.sarvam_tts_model
    )
