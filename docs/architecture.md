---
title: Architecture
description: Components, data model, request flow and security of PRAYOGA
---

# Architecture

```text
Browser
  │  same origin
Next.js (App Router, client-rendered app shell)
  │  rewrite /api/* -> BACKEND_URL
FastAPI
  ├─ api/v1      validation, authorization, HTTP
  ├─ services    learning rounds, growth, localized views
  ├─ engines     pure functions: evaluation, units, scoring, recommendation, missions
  ├─ content     validated multilingual catalog (in memory)
  └─ models      SQLAlchemy -> SQLite or PostgreSQL
```

## Frontend

* TanStack Query holds server data. Token, language and theme live in `localStorage`
  through a small external store (`src/stores/preferences.ts`).
* React Hook Form and Zod validate onboarding, profile and mission forms.
* The API localizes content to the student's language; `src/locales` localizes the UI.
* Navigation is a bottom bar on mobile and a sidebar with a progress panel on desktop.

## Data model

Implemented tables: `users`, `student_profiles`, `challenge_rounds`, `challenge_attempts`,
`saved_discoveries`, `mission_submissions`, `generated_challenges`, `api_usage`. They have
created and updated timestamps and indexes on ownership columns; student-owned rows cascade
on delete. `api_usage` keeps only counts, models, durations and error codes.

The wider model (parent links, subjects, concepts, discoveries, challenges, community,
family groups) is added when a feature needs it. Interests and goals are JSON on the
profile. Concept mastery and recommendations are computed on read.

## Ask PRAYOGA flow

```text
receipt crop -> /discover/receipt -> Document AI -> learner verifies quantity and total
question -> /challenges/{id}/translate -> Sarvam Translate -> compare with original
speech -> /voice/transcribe -> Saaras -> learner reviews transcript
text   -> /challenges/generate (full learner request)
            Sarvam 105B authors topic, setting, story, quantities, question and expression
            blind 105B review supplies a second expression
            engines/verified_math checks exact agreement and input use
            105B writes multilingual versions, engines/narrative checks digits and scripts
            stored in generated_challenges, built into the same Challenge model
       -> /voice/synthesize -> Bulbul
answer -> /challenges/{id}/evaluate -> engines/evaluation decides correctness,
                                       Sarvam 105B judges the explanation
       -> /challenges/{id}/transfer -> same concept, different setting
```

Generated challenges reuse the existing attempt, hint, reveal, save and scoring paths.

## Request flow for an answer

1. The student submits an answer; the API resolves the profile from the bearer token.
2. `engines/evaluation` parses and checks it against the server-side key.
3. `services/learning` records the attempt in the current round.
4. A wrong answer returns a hint and any matching misconception. A right answer returns a
   reasoning question first, then the explanation and a follow-up in a new context.

## Recommendation

`0.30 gap + 0.25 interest + 0.20 difficulty fit + 0.15 context novelty + 0.10 revision`,
each between 0 and 1. Recently solved challenges are filtered out, and a greedy re-rank
spreads concepts and subjects. Each item carries the reasons shown to the student.

## Security and privacy

* Nickname only; no email, school or location is collected.
* Only token hashes are stored. Data is scoped by profile and deletable from Profile.
* Photos chosen in Scan are previewed on the device and are not uploaded.
* Voice recordings are sent to Sarvam for transcription and are not stored. Request text,
  explanations and challenge text go to Sarvam; the API key stays on the backend.
* Answers and explanations are parsed as data; nothing is evaluated as code, and the model
  is told never to follow instructions found in them.
* AI calls are rate limited and capped per day (see
  [Sarvam integration](sarvam-integration.md)).
* Gaps before real child accounts: parental consent and session expiry.
