---
title: Sarvam integration
description: Status, design and verification of Sarvam AI services
---

# Sarvam integration

## Status

| Capability                | Status                                                |
|---------------------------|-------------------------------------------------------|
| Text to speech (Bulbul)   | **Integrated and verified** with real calls, 26 December 2026 |
| Speech to text            | Not integrated                                        |
| Language model            | Not integrated; content is curated                    |
| Translation               | Not integrated; translations are authored             |
| Vision and documents      | Not integrated; objects are chosen manually           |

## Text to speech

* Endpoint: `POST https://api.sarvam.ai/text-to-speech`
  ([API reference](https://docs.sarvam.ai/api-reference/text-to-speech/convert))
* Authentication: `api-subscription-key` header, from `SARVAM_API_KEY` in `backend/.env`
* Model: `bulbul:v4-flash`, `output_audio_codec: mp3`, `pace: 1.15`,
  `enable_preprocessing: true`
* Response: base64 audio in `audios[]`; limit 2,500 characters per request

| App language | `language_code` | `speaker`              |
|--------------|-----------------|------------------------|
| Telugu       | `te-IN`         | `kavitha_te_narration` |
| Hindi        | `hi-IN`         | `ritu_hi_edtech`       |
| English      | `en-IN`         | `ritu_en_edtech`       |

```text
Listen button -> api.synthesize (browser, session token only)
  -> Next.js /api proxy
  -> FastAPI POST /api/v1/voice/synthesize
  -> services/sarvam_tts.py  (key added here, never sent to the browser)
  -> Sarvam -> MP3 -> played in the browser
```

### Behaviour

* No browser-voice, recorded or mock fallback. A failure is shown to the student.
* 8 second timeout; one retry on connection errors, 429, 500, 502 and 503.
* Successful audio is cached in memory (128 entries) to save credits.
* Response headers: `X-Audio-Source` (`sarvam` or `cache`), `X-Sarvam-Request-Id`,
  `X-Sarvam-Model`.

| Error code       | HTTP | Cause                                |
|------------------|------|--------------------------------------|
| `not_configured` | 503  | `SARVAM_API_KEY` is empty            |
| `invalid_key`    | 502  | Sarvam returned 401 or 403           |
| `no_credits`     | 502  | Sarvam returned 402                  |
| `rate_limited`   | 429  | Sarvam returned 429 after a retry    |
| `timeout`        | 504  | No answer in time                    |
| `unreachable`    | 502  | Could not connect                    |
| `rejected`       | 502  | Sarvam returned 400 or 422           |
| `upstream_error` | 502  | Other status, or no usable audio     |

### Verify

From `backend/`, this makes three real calls and prints Sarvam request IDs:

```powershell
.venv\Scripts\python -m scripts.verify_sarvam_tts
```

`GET /api/v1/health` only reports whether a key is present, not whether it works.

### Before deployment

Add per-student rate limiting, a configurable credit cap and persistent usage logging.

## Next integrations

Read the current documentation before each one, keep provider code behind a service, label
any fallback, treat uploads as untrusted and do not retain raw student audio.
