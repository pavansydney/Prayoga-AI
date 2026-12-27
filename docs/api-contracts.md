---
title: API contracts
description: Versioned REST endpoints
---

# API contracts

Base path `/api/v1`. The running backend serves full schemas at `/docs` and `/openapi.json`.
Except `health` and `onboarding`, every route needs `Authorization: Bearer <token>`.

| Method and path                         | Purpose                                         |
|-----------------------------------------|-------------------------------------------------|
| `GET /health`                           | Status; `sarvam` says whether a key is present  |
| `GET /ai/status`                        | Enabled features, models and today's call counts |
| `POST /voice/synthesize`                | `{challenge_id, part, level?, language}`; MP3   |
| `POST /voice/transcribe`                | Multipart `file` (WAV) and `language`           |
| `POST /ask/understand`                  | `{text}`; concept and setting                   |
| `POST /challenges/generate`             | `{concept?, context?, difficulty?, language?, grade?, receipt?: {total,count}}` |
| `POST /challenges/{id}/evaluate`        | `{answer?, explanation?}`; feedback and next step |
| `POST /challenges/{id}/transfer`        | Same concept in a new setting                   |
| `GET /concepts/{id}/journey`            | Settings tried for a concept                    |
| `POST /onboarding`                      | `{profile}`; returns a token |
| `GET /profile`, `PUT /profile`          | Read or update the student                      |
| `DELETE /profile`                       | Delete the student and all their data           |
| `GET /feed?exclude=&concept=`           | Up to five recommended challenges               |
| `GET /challenges/{id}`                  | One localized challenge, without the key        |
| `POST /challenges/{id}/attempt`         | `{answer, unit?, source?}`                      |
| `POST /challenges/{id}/hint`            | Next progressive hint                           |
| `POST /challenges/{id}/reveal`          | Answer and explanation, on request              |
| `POST /challenges/{id}/reasoning`       | `{option_id}` for the "why" check               |
| `POST /discover/receipt` | Redacted PNG via multipart file, returns count and total |
| `POST /challenges/{id}/translate` | Source and target language codes for a reading aid |
| `GET /diagnostic`                       | Three textbook questions for the grade          |
| `GET /concepts`                         | Concept catalog with evidence counts            |
| `GET /discoveries/saved`                | Bookmarks                                       |
| `PUT`, `DELETE /discoveries/{id}/save`  | Add or remove a bookmark                        |
| `GET /discover/objects[/{id}]`          | Object library                             |
| `POST /discover/text`                   | `{description}`; keyword match, no AI           |
| `GET /missions`                         | Missions with this student's status             |
| `POST /missions/{id}/submit`            | `{values}`; verified deterministically          |
| `GET /growth`                           | Indicators from real activity                   |
| `GET /mastery`, `GET /recommendations`  | Per-concept mastery and ranked suggestions      |

Errors use `{"detail": ...}`: `401` no valid token, `404` unknown id, `409` no pending
reasoning question or content not yet available, `422` invalid input. Sarvam and limit
errors also carry a `code`; see [Sarvam integration](sarvam-integration.md).

Not yet implemented (see [TASKS.md](../TASKS.md)): `discover/image`, `missions/generate`,
`community*` and `parent/insights`.
