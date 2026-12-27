"""Sarvam TTS tests. The HTTP transport is faked here only; nothing in the app fakes audio."""

import base64
import json
import logging

import httpx
import pytest

from app.main import app
from app.services.sarvam_tts import SarvamTextToSpeechService, clear_cache, get_tts_service

URL = "/api/v1/voice/synthesize"
KEY = "test-key-not-real"
AUDIO = b"ID3-fake-mp3-bytes"
OK = httpx.Response(200, json={"request_id": "req-1", "audios": [base64.b64encode(AUDIO).decode()]})


@pytest.fixture
def sarvam():
    """Route the service through a fake transport and record the outgoing requests."""
    clear_cache()
    state = {"key": KEY, "responses": [OK], "requests": []}

    def handler(request):
        state["requests"].append(request)
        responses = state["responses"]
        result = responses.pop(0) if len(responses) > 1 else responses[0]
        if isinstance(result, Exception):
            raise result
        return result

    app.dependency_overrides[get_tts_service] = lambda: SarvamTextToSpeechService(
        state["key"], transport=httpx.MockTransport(handler), sleep=lambda _: None
    )
    yield state
    app.dependency_overrides.clear()
    clear_cache()


def speak(client, headers, challenge_id="percentages-f", language="te-IN", **extra):
    body = {"challenge_id": challenge_id, "language": language, **extra}
    return client.post(URL, json=body, headers=headers)


@pytest.mark.parametrize(
    ("language", "speaker"),
    [("te-IN", "kavitha_te_narration"), ("hi-IN", "ritu_hi_edtech"), ("en-IN", "ritu_en_edtech")],
)
def test_sends_documented_request_and_returns_decoded_audio(client, student, sarvam, language, speaker):
    response = speak(client, student, language=language)
    assert response.status_code == 200
    assert response.content == AUDIO and response.headers["content-type"] == "audio/mpeg"
    assert response.headers["x-sarvam-request-id"] == "req-1"

    sent = sarvam["requests"][0]
    assert str(sent.url) == "https://api.sarvam.ai/text-to-speech"
    assert sent.headers["api-subscription-key"] == KEY
    body = json.loads(sent.content)
    assert body["model"] == "bulbul:v4-flash"
    assert (body["language_code"], body["speaker"]) == (language, speaker)


def test_missing_key_is_reported_without_calling_sarvam(client, student, sarvam):
    sarvam["key"] = ""
    response = speak(client, student)
    assert response.status_code == 503 and response.json()["code"] == "not_configured"
    assert sarvam["requests"] == []


@pytest.mark.parametrize(
    ("upstream", "code", "status", "calls"),
    [
        (httpx.Response(403, json={"error": {"code": "invalid_api_key_error", "message": KEY}}), "invalid_key", 502, 1),
        (httpx.Response(402, json={"error": {"code": "insufficient_quota_error"}}), "no_credits", 502, 1),
        (httpx.Response(400, json={"error": {"message": "bad speaker"}}), "rejected", 502, 1),
        (httpx.Response(429, text="slow down"), "rate_limited", 429, 2),
        (httpx.Response(500, text="oops"), "upstream_error", 502, 2),
        (httpx.Response(200, json={"audios": []}), "upstream_error", 502, 1),
        (httpx.ConnectError("no route"), "unreachable", 502, 2),
        (httpx.ReadTimeout("slow"), "timeout", 504, 1),
    ],
)
def test_sarvam_failures_are_explicit_and_never_leak_the_key(
    client, student, sarvam, caplog, upstream, code, status, calls
):
    sarvam["responses"] = [upstream]
    with caplog.at_level(logging.DEBUG):
        response = speak(client, student)
    assert (response.status_code, response.json()["code"]) == (status, code)
    assert len(sarvam["requests"]) == calls
    assert KEY not in response.text and KEY not in caplog.text


def test_transient_failure_is_retried_and_success_is_cached(client, student, sarvam):
    sarvam["responses"] = [httpx.Response(503, text="busy"), OK]
    first = speak(client, student)
    second = speak(client, student)
    assert first.content == second.content == AUDIO
    assert [first.headers["x-audio-source"], second.headers["x-audio-source"]] == ["sarvam", "cache"]
    assert len(sarvam["requests"]) == 2


def test_requires_a_session_and_valid_input(client, student, sarvam):
    assert speak(client, {}).status_code == 401
    assert speak(client, student, challenge_id="missing").status_code == 404
    assert speak(client, student, part="anything").status_code == 422
    assert speak(client, student, language="fr-FR").status_code == 422
    assert client.post(URL, json={"text": "free text", "language": "en-IN"}, headers=student).status_code == 422
    assert sarvam["requests"] == []
