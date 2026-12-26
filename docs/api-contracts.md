---
title: API contracts
description: Versioned REST endpoints implemented in Phase 1
---

# API contracts

Base path `/api/v1`. The running backend serves full schemas at `/docs` and `/openapi.json`.
Except `health` and `onboarding`, every route needs `Authorization: Bearer <token>`.

| Method and path                         | Purpose                                         |
|-----------------------------------------|-------------------------------------------------|
| `GET /health`                           | Status; `sarvam` says whether a key is present  |
| `POST /voice/synthesize`                | `{text, language}`; MP3 from Sarvam             |
| `POST /onboarding`                      | `{demo: true, language}` or `{profile}`; returns a token |
| `GET /profile`, `PUT /profile`          | Read or update the student                      |
| `DELETE /profile`                       | Delete the student and all their data           |
| `GET /feed?exclude=&concept=`           | Up to five recommended challenges               |
| `GET /challenges/{id}`                  | One localized challenge, without the key        |
| `POST /challenges/{id}/attempt`         | `{answer, unit?, source?}`                      |
| `POST /challenges/{id}/hint`            | Next progressive hint                           |
| `POST /challenges/{id}/reveal`          | Answer and explanation, on request              |
| `POST /challenges/{id}/reasoning`       | `{option_id}` for the "why" check               |
| `GET /diagnostic`                       | Three textbook questions for the grade          |
| `GET /concepts`                         | Concept catalog with evidence counts            |
| `GET /discoveries/saved`                | Bookmarks                                       |
| `PUT`, `DELETE /discoveries/{id}/save`  | Add or remove a bookmark                        |
| `GET /discover/objects[/{id}]`          | Demo object library                             |
| `POST /discover/text`                   | `{description}`; keyword match, no AI           |
| `GET /missions`                         | Missions with this student's status             |
| `POST /missions/{id}/submit`            | `{values}`; verified deterministically          |
| `GET /growth`                           | Indicators from real activity                   |
| `GET /growth/sample`                    | Fictional preview, `sample: true`               |
| `GET /mastery`, `GET /recommendations`  | Per-concept mastery and ranked suggestions      |

Errors use `{"detail": ...}`: `401` no valid token, `404` unknown id, `409` no pending
reasoning question, `422` invalid input. Speech errors also carry a `code`; see
[Sarvam integration](sarvam-integration.md).

Not yet implemented (see [TASKS.md](../TASKS.md)): `discover/image`, `challenges/generate`,
`missions/generate`, `voice/transcribe`, `translate`, `community*` and `parent/insights`.
