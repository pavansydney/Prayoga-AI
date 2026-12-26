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
- [x] Demo and custom onboarding with optional warm-up
- [x] Responsive navigation, discovery feed with a five-card stopping point
- [x] Scan: demo objects and receipt, text description, on-device photo preview
- [x] Six safe missions with deterministic verification
- [x] Growth dashboard: radar, weekly activity, heatmap, comparison, labelled sample
- [x] Profile editing, language switching, data deletion
- [x] Backend tests, lint, type check, production build, browser walkthrough

## Priority: Sarvam text to speech (complete)

- [x] Backend service and `POST /api/v1/voice/synthesize` using `bulbul:v4-flash`
- [x] Listen button on challenge cards in Telugu, Hindi and English
- [x] Verified with real Sarvam calls in all three languages
- [ ] Record the 15-second demonstration ([demo script](docs/demo-script.md))
- [ ] Native-speaker check of pronunciation and pace

## Before the demo

- [ ] Native-speaker review of the Telugu and Hindi text
- [ ] Teacher review of the challenge content and grade levels

## Phase 2: more Sarvam AI (next)

- [ ] Speech-to-text answers with transcript correction (demo journey step 5)
- [ ] Rate limit, credit cap and `ai_usage_logs` for Sarvam calls
- [ ] Socratic hints and reasoning feedback from the LLM, validated by Pydantic
- [ ] Translation service and `POST /api/v1/translate`
- [ ] Vision provider and `POST /api/v1/discover/image` with metadata stripping
- [ ] `POST /api/v1/challenges/generate` with deterministic numeric validation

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
