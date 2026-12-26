---
title: PRAYOGA AI
description: Experiential learning web app with Sarvam Bulbul read-aloud in Telugu, Hindi and English
---

# PRAYOGA AI

**PRAYOGA (ప్రయోగ): the world is your classroom.**

A web app for students in Classes 5 to 10 that connects school concepts to everyday
situations, then checks whether the student can apply the same idea somewhere new. It works
in English, Telugu and Hindi.

This is a hackathon prototype that runs locally. It is not deployed. Its only AI
integration is **Sarvam Bulbul text to speech**; questions, translations and answer checking
are written into the code.

## Product Demonstration

### Sarvam AI — Day 2 Checkpoint

Experience how PRAYOGA transforms everyday situations into multilingual learning experiences
using Sarvam AI.

This demonstration showcases a cricket-based mathematics challenge narrated in Telugu using
Sarvam's Bulbul v4 Flash Text-to-Speech model. Sarvam provides the voice; the question and
its translation are written into the app.

**[▶ Watch 15-second Demo](https://github.com/user-attachments/assets/88d0c726-50d9-4e68-8896-78a0231caf49)**

https://github.com/user-attachments/assets/88d0c726-50d9-4e68-8896-78a0231caf49

Also available as [a file in this repository](docs/demos/prayoga-demo-15s.mp4) and in the
[Day 2 demo issue](https://github.com/pavansydney/Prayoga-AI/issues/1).

*Recorded from the running app in an automated browser. The soundtrack is the MP3 that Sarvam
returned during that take, added at the moment playback started. The orange circles mark
taps.*

| Item                | Detail                        |
|---------------------|-------------------------------|
| AI provider         | Sarvam AI                     |
| Model               | `bulbul:v4-flash`             |
| Capability          | Multilingual text to speech   |
| Supported languages | English, Telugu and Hindi     |
| Frontend            | Next.js                       |
| Backend             | Python FastAPI                |

```mermaid
flowchart TD
    A["Learning Challenge"] --> B["Next.js Frontend"]
    B -->|question text| C["FastAPI Backend"]
    C -->|API key added on the server| D["Sarvam Bulbul v4 Flash"]
    D --> E["Generated MP3 Audio"]
    E -->|returned through the backend| F["Student Audio Playback"]
```

## What works

* **Onboarding:** language, class, interests and goals with an optional warm-up, or a
  one-tap fictional demo student
* **Challenges:** 40 curated questions across 12 concepts in maths, physics and everyday
  science, with multiple-choice, numeric, slider and prediction formats, hints and a "why"
  check
* **Listen button:** reads the question card aloud with a Sarvam voice
* **Discovery feed:** ordered by a weighted formula, with a stopping point after five cards
* **Growth:** an experimental knowledge transfer score, charts, a mastery map and a sample
  view clearly labelled as fictional
* **Scan:** choose one of ten demo objects or a sample receipt, or describe an object
  (keyword match). A photo can be previewed on the device but is not recognized or uploaded
* **Missions:** six safe activities; numeric submissions are checked by rules
* **Profile:** language switching, light and dark themes, data deletion

## Not implemented

AI question generation, AI translation, image or receipt recognition, spoken answers,
lessons from textbook pages, community and family challenges, parent insights, real user
accounts and deployment. The Telugu and Hindi text has not yet been reviewed by native
speakers. Progress is tracked in [TASKS.md](TASKS.md).

## Architecture

```text
Browser
  -> Next.js (App Router, TypeScript, Tailwind, shadcn/ui)
       rewrites /api/* to the backend
  -> FastAPI
       engines/   deterministic answer checking, scoring, recommendations
       content/   validated trilingual questions, objects and missions
       services/  learning records and Sarvam text to speech
  -> SQLite (PostgreSQL supported by configuration, untested)
```

* Learning content is versioned code; the database stores only student activity.
* Answer keys stay on the server until the student solves a question or asks to see them.
* Sessions are random bearer tokens, stored only as hashes. Only a nickname is collected.

## Sarvam integration

| Item     | Value |
|----------|-------|
| Product  | Text to speech |
| Model    | `bulbul:v4-flash` |
| Endpoint | `POST https://api.sarvam.ai/text-to-speech` |
| Voices   | `kavitha_te_narration`, `ritu_hi_edtech`, `ritu_en_edtech` |

The browser sends the card's text to `POST /api/v1/voice/synthesize`. The backend adds the
API key, calls Sarvam and returns MP3 audio, so the key never reaches the browser. There is
no browser-voice or recorded fallback: a missing key or failed request shows an error.
Successful audio is cached in memory. Details are in
[Sarvam integration](docs/sarvam-integration.md).

## Setup

You need Python 3.11 or later, [uv](https://docs.astral.sh/uv/), Node.js 20.9 or later, and
a Sarvam API key for the Listen button.

### 1. Backend

```powershell
cd backend
uv venv .venv
uv pip install -r requirements-dev.txt --python .venv
```

Create `backend/.env`, which Git ignores, containing your key:

```text
SARVAM_API_KEY=<your-sarvam-api-key>
```

Then start the server at <http://localhost:8000> (API docs at `/docs`):

```powershell
.venv\Scripts\python -m uvicorn app.main:app --port 8000
```

On macOS or Linux, use `.venv/bin/python`. Database migrations run at startup.

### 2. Frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open <http://localhost:3000> and choose **Explore the demo**.

### 3. Verify Sarvam (optional)

From `backend`, this makes three real calls, which use a little credit:

```powershell
.venv\Scripts\python -m scripts.verify_sarvam_tts
```

## Configuration

See [.env.example](.env.example).

| Variable         | Where    | Purpose                                                  |
|------------------|----------|----------------------------------------------------------|
| `SARVAM_API_KEY` | backend  | Sarvam text to speech                                    |
| `DATABASE_URL`   | backend  | PostgreSQL URL; empty means SQLite                       |
| `CORS_ORIGINS`   | backend  | Only needed if a browser calls the API directly          |
| `BACKEND_URL`    | frontend | Proxy target for `/api/*`; set it before `npm run build` |

PostgreSQL also needs `uv pip install "psycopg[binary]" --python .venv`.

## Checks

```powershell
# in backend
.venv\Scripts\python -m pytest
.venv\Scripts\ruff check .

# in frontend
npm run lint
npm run typecheck
npm run build
```

## Before any public deployment

The speech endpoint has no rate limit or spending cap, and anyone can start a demo session,
so a public instance could drain your Sarvam credits. Real child accounts would also need
parental consent, proper authentication and session expiry.

## Documentation

* [Architecture](docs/architecture.md)
* [API contracts](docs/api-contracts.md)
* [Scoring methodology](docs/scoring-methodology.md)
* [Sarvam integration](docs/sarvam-integration.md)
* [Demo script](docs/demo-script.md)
