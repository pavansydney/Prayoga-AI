---
description: Persistent project context and architecture decisions for PRAYOGA
---

# PRAYOGA project context

PRAYOGA (ప్రయోగ), "The world is your classroom", is an experiential learning web app for
Indian students aged 10 to 15 (Classes 5 to 10), in English (`en-IN`), Telugu (`te-IN`) and
Hindi (`hi-IN`). It was built for the Sarvam Year-End Hackathon, track "Learn a New Skill".

The differentiator: measure whether a student can independently apply an academic concept in
unfamiliar real-world situations, not just answer textbook questions.

Product pillars: Discover (objects to concepts), Apply (concepts to missions) and Social
(curated, moderated family and community challenges). Social is planned, not built. Sarvam
is used for the language model (105B), speech to text (Saaras) and speech (Bulbul).

Progress is tracked in [TASKS.md](../TASKS.md). Design detail lives in [docs/](../docs/).

## Repository layout

```text
frontend/  Next.js App Router, TypeScript strict, Tailwind v4, shadcn/ui
  src/app/         routes; the signed-in area is the (app) group
  src/features/    challenge, discovery, scan, missions, growth, onboarding, profile
  src/components/  layout shell, illustrations, ui primitives
  src/locales/     en.ts is the key source; te.ts and hi.ts are typed against it
  src/services/    the only place that calls the API
backend/   FastAPI, Pydantic, SQLAlchemy, Alembic
  app/content/     curated multilingual concepts, challenges, objects, missions, blueprints
  app/engines/     pure deterministic logic: evaluation, scoring, narrative, audio, numbers
  app/services/    persistence, views, Sarvam clients, generation, tutor, usage limits
  app/api/v1/      thin route handlers
```

## Commands

Backend (from `backend/`):

```powershell
uv venv .venv
uv pip install -r requirements-dev.txt --python .venv
.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
.venv\Scripts\python -m pytest
.venv\Scripts\ruff check .
```

Frontend (from `frontend/`): `npm install`, `npm run dev`, `npm run lint`,
`npm run typecheck`, `npm run build`.

## Architecture decisions

1. Modular monolith: one FastAPI service and one Next.js app. No microservices or queues.
2. The browser calls only the Next.js origin; `/api/*` is rewritten to `BACKEND_URL`.
3. Learning content is versioned code validated by Pydantic. The database stores student
   state only. AI-generated challenges must pass the same `Challenge` model.
4. All arithmetic is deterministic. Numeric answer keys come from named formulas in
   `content/schema.py`. Never use `eval` or `exec` on any input or generated text.
5. Answer keys, misconception maps and explanations never leave the server before the
   student has earned or requested them.
6. Mastery is computed on read from `challenge_rounds`, so there is no cached mastery table
   to drift. The first submission of a round is the evidence; a new round starts 12 hours
   after a challenge is solved or revealed.
7. Sessions are opaque bearer tokens (only the SHA-256 hash is stored). Every student query
   is filtered by the authenticated profile id.
8. SQLite for local development; `DATABASE_URL` switches to PostgreSQL. Schema changes need
   an Alembic revision (`alembic revision --autogenerate`), and `alembic check` must pass.
9. Provider-specific AI code goes behind services in `app/services/` (`ai/`, `studio/`,
   `sarvam_tts.py`). Speech is Sarvam only: no browser-voice, recorded or mock fallback, and
   failures are shown. Text AI may fall back to deterministic templates or rules, which must
   be labelled.
10. The language model never decides numbers, answers or correctness. It retells a
    server-built problem (checked by `engines/narrative.py`) and judges explanations only.
11. Every provider call goes through `services/usage.py` so rate and daily limits apply.
    Never log or store prompts, transcripts or audio.

## Rules for changes

* Never claim an integration works unless it was verified against the real service. Read the
  current official Sarvam documentation before writing any Sarvam code.
* Keep API keys on the backend and out of git. Keep private package feed URLs out of
  lockfiles (`frontend/.npmrc` and `uv pip compile --no-emit-index-url`).
* Every user-facing string goes in all three locales and all content in all three languages.
* No dead buttons or placeholder pages. Label sample or demo data as such.
* Transfer and mastery numbers are experimental indicators; never label a student weak.
* Children's safety: nicknames only, no public networking, no stranger messaging, no
  hazardous missions (flames, mains electricity, roads, climbing, sharp tools).
* Do not commit or push without the repository owner's approval.
