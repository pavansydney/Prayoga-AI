---
title: Sarvam integration
description: Status, design and verification of Sarvam AI services
---

# Sarvam integration

## Status

| Capability                  | Status                                                        |
|-----------------------------|---------------------------------------------------------------|
| Text to speech (Bulbul)     | **Integrated and verified** with real calls, 26 December 2026 |
| Language model (Sarvam 105B) | **Integrated and verified** with real calls, 27 December 2026 |
| Speech to text (Saaras)     | **Integrated and verified** with real calls, 27 December 2026 |
| Translation                 | Verified EN to TE through Sarvam Translate             |
| Vision and documents        | Verified receipt line extraction through Document AI                   |

The verification used a Bulbul recording as the student's voice. Recognition of real
children speaking in noisy rooms has not been tested.

## Shared behaviour

* Code: `services/ai/client.py` (language model and speech to text) and
  `services/sarvam_tts.py`. Authentication is the `api-subscription-key` header, from
  `SARVAM_API_KEY` in `backend/.env`.
* One retry on connection errors, 429, 500, 502 and 503. A read timeout is not retried.
* No browser-voice, recorded or mock fallback for speech. A failure is shown to the student.

| Error code                              | HTTP | Cause                                |
|-----------------------------------------|------|--------------------------------------|
| `not_configured`                        | 503  | `SARVAM_API_KEY` is empty            |
| `invalid_key`                           | 502  | Sarvam returned 401 or 403           |
| `no_credits`                            | 502  | Sarvam returned 402                  |
| `provider_rate_limited`, `rate_limited` | 429  | Sarvam or this app's limit           |
| `daily_limit`                           | 429  | This app's daily allowance           |
| `timeout`                               | 504  | No answer in time                    |
| `unreachable`                           | 502  | Could not connect                    |
| `rejected`                              | 502  | Sarvam refused the request           |
| `upstream_error`, `invalid_response`    | 502  | Other status, or unusable output     |

## Language model

* `POST https://api.sarvam.ai/v2/chat/completions`, model `sarvam-105b`
  ([API reference](https://docs.sarvam.ai/api-reference/chat/chat-completions-v2))
* Structured output with `response_format: json_schema` (strict), validated by Pydantic
* Reasoning is off by default (`reasoning_effort: null`) for speed; set
  `SARVAM_LLM_REASONING_EFFORT` to change it

| Task                  | Guard                                                                   |
|-----------------------|-------------------------------------------------------------------------|
| Understand a request  | Fixed concept and setting lists; keyword fallback; off-topic declined    |
| Write a story         | Server picks numbers and computes the answer; see the checks below       |
| Verify a story        | A second call reads the quantities back blind and they must match        |
| Judge an explanation  | Correctness is already decided by code; score clamped to the status band |

A story is rejected if a quantity is missing, a new number appears, the answer is revealed,
the script is wrong for the language or an unsafe word appears. After two failures, the app
rejects the generation and offers a retry. Explanations that say they were guessing are never
scored. Tutor feedback that would reveal the answer is replaced.

## Speech to text

* `POST https://api.sarvam.ai/speech-to-text`, model `saaras:v4`, `mode: transcribe`
  ([API reference](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe))
* The browser converts the recording to 16 kHz mono WAV; the server checks the real length
  (up to 20 seconds) and size (up to 2 MB)
* Audio is forwarded and not stored. Spoken numbers are read in English, Telugu and Hindi;
  two different numbers ask the student which one they meant.

## Text to speech

* Endpoint: `POST https://api.sarvam.ai/text-to-speech`
  ([API reference](https://docs.sarvam.ai/api-reference/text-to-speech/convert))
* Model: `bulbul:v4-flash`, `output_audio_codec: mp3`, `pace: 1.15`,
  `enable_preprocessing: true`
* Response: base64 audio in `audios[]`; limit 2,500 characters per request

| App language | `language_code` | `speaker`              |
|--------------|-----------------|------------------------|
| Telugu       | `te-IN`         | `kavitha_te_narration` |
| Hindi        | `hi-IN`         | `ritu_hi_edtech`       |
| English      | `en-IN`         | `ritu_en_edtech`       |

```text
Listen button -> api.synthesize {challenge_id, part, level, language}
  -> Next.js /api proxy
  -> FastAPI POST /api/v1/voice/synthesize  (only text the student may see)
  -> services/sarvam_tts.py  (key added here, never sent to the browser)
  -> Sarvam -> MP3 -> played in the browser
```

* The browser cannot send free text. Hints must be unlocked and explanations earned.
* 8 second timeout. Successful audio is cached in memory (128 entries).
* Response headers: `X-Audio-Source` (`sarvam` or `cache`), `X-Sarvam-Request-Id`,
  `X-Sarvam-Model`.

## Credit protection

Every provider call is reserved in the `api_usage` table before it is made.

| Setting                        | Default | Scope                                 |
|--------------------------------|---------|---------------------------------------|
| `AI_MAX_REQUESTS_PER_MINUTE`   | 10      | Learner actions per session           |
| `AI_APP_REQUESTS_PER_MINUTE`   | 40      | Provider calls, whole app             |
| `AI_DAILY_REQUEST_LIMIT`       | 100     | Provider calls per 24 hours           |
| `AI_DAILY_LLM_LIMIT`           | 60      | Language model calls per 24 hours     |
| `AI_DAILY_TTS_LIMIT`           | 60      | New speech requests per 24 hours      |
| `AI_DAILY_STT_LIMIT`           | 40      | Transcriptions per 24 hours           |

These are request counts, not rupees. Duplicate requests in flight are rejected, and cached
audio and repeated evaluations do not call Sarvam again. `GET /api/v1/ai/status` shows the
counts.

### Verify

From `backend/`, this makes three real speech calls and prints Sarvam request IDs:

```powershell
.venv\Scripts\python -m scripts.verify_sarvam_tts
```

`GET /api/v1/health` only reports whether a key is present, not whether it works.

## Receipt and reading services

Receipt extraction uses one POST and bounded status and result GETs. The defaults are
five submissions and 45 reads per rolling day. Translation defaults to 20 requests.
All share the app-wide ceiling. Provider HTTP retries on other services may exceed
logical ledger counts. A ledger entry does not represent a fixed credit cost.
Do not send personal details. An explicit send action forwards the cropped receipt
to Sarvam. Provider retention is outside the app.

## Next integrations

Read the current documentation before each one, keep provider code behind a service, label
any fallback, treat uploads as untrusted and do not retain raw student audio.
