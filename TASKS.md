---
title: PRAYOGA tasks
description: Development progress by phase
---

# PRAYOGA tasks

## Phase 1: working foundation (complete, awaiting review)

- [x] Monorepo structure, `.gitignore`, `.env.example`, Copilot instructions
- [x] FastAPI backend, SQLAlchemy models, Alembic migration, token sessions
- [x] 12 concepts and 40 challenges in English, Telugu and Hindi
- [x] Deterministic evaluation, unit conversion, hints, reveal, reasoning checks
- [x] Knowledge transfer scoring and weighted recommendation engine
- [x] Design system, light and dark themes, reduced motion, Indic fonts
- [x] Learner onboarding with optional warm-up
- [x] Responsive navigation, discovery feed with a five-card stopping point
- [x] Scan: receipt extraction with confirmation, object index and text search
- [x] Six safe missions with deterministic verification
- [x] Growth dashboard: radar, weekly activity, heatmap, comparison using actual activity
- [x] Profile editing, language switching, data deletion
- [x] Backend tests, lint, type check, production build, browser walkthrough

## Priority: Sarvam text to speech (complete)

- [x] Backend service and `POST /api/v1/voice/synthesize` using `bulbul:v4-flash`
- [x] Listen button on challenge cards in Telugu, Hindi and English
- [x] Verified with real Sarvam calls in all three languages
- [x] Record the 15-second demonstration ([demo script](docs/demo-script.md))
- [ ] Native-speaker check of pronunciation and pace

## Day 3: Ask PRAYOGA (complete, awaiting review)

- [x] Usage ledger with per-session, per-minute and daily limits
- [x] Sarvam 105B request understanding and story generation with deterministic checks
- [x] Saaras voice input for requests, answers and explanations
- [x] Reasoning feedback, adaptive hints and reasoning scores
- [x] Cross-context transfer and concept journey
- [x] Listen button limited to server content
- [x] Tests, lint, build, migration check and a live browser journey
- [ ] Try voice input with a real student and microphone
- [ ] Native-speaker check of generated Telugu and Hindi stories and tutor feedback
- [ ] Record the Day 3 demonstration ([demo script](docs/day3-demo.md))

## Before the demo

- [ ] Native-speaker review of the Telugu and Hindi text
- [ ] Teacher review of the challenge content and grade levels

## Phase 2: more Sarvam AI (next)

- [x] Reading aid via `POST /api/v1/challenges/{id}/translate`
- [x] Document AI via `POST /api/v1/discover/receipt` with PNG metadata stripping

## Phase 3: apply and social

- [ ] Reverse learning from a concept or textbook page (`POST /api/v1/missions/generate`)
- [ ] Voice and photo mission submissions
- [ ] Demo community with moderation and family challenges (demo journey step 11)
- [ ] Parent insights
- [ ] Concept network visualisation

## Phase 4: deployment and accounts

- [ ] Deploy frontend to Vercel and backend to Render
- [ ] Supabase PostgreSQL: verify migrations, add access policies
- [ ] Parental consent and real authentication before any real child account
- [ ] Session expiry, rate limiting and abandoned demo-data cleanup
