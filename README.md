---
title: PRAYOGA AI
description: Voice-first experiential learning app using Sarvam 105B, Saaras, Bulbul, Translate and Document AI in Telugu, Hindi and English
---

# PRAYOGA AI

**PRAYOGA (ప్రయోగ): the world is your classroom.**

**Sarvam Year-End Hackathon · Learn a New Skill · Dvaya Labs**

[**Try it live**](https://prayoga-ai-dev-5cfc.centralindia.cloudapp.azure.com/) (no sign-up: tap Cricket, Shopping,
Cooking or Space) · [Demo script](docs/demo-script.md) · [Short demo](docs/demos/prayoga-demo-15s-latest.mp4)

> A student can score full marks in mathematics and still struggle to understand a discount at a shop.

PRAYOGA measures whether a student can **use** a skill, not only whether they got one answer right:

1. **Learn** through something they love, spoken or typed in Telugu, Hindi or English.
2. **Explain** the method. "I just guessed it" is not accepted; the tutor asks which operation and why.
3. **Transfer** the same idea to a different part of life, without help.
4. **See evidence** in a skill passport built only from first attempts in each setting.

### Why not just ask a general AI assistant?

A chatbot can explain percentages with cricket. PRAYOGA also checks every number with exact arithmetic,
rejects impossible situations (wins can never exceed matches played), refuses to count guesses or assisted
work as independent, remembers possible misconceptions and asks the student to prove the idea somewhere new.

## Architecture

```mermaid
flowchart LR
    S[Student<br/>voice or text] --> W[Next.js]
    W --> A[FastAPI]
    A --> G[105B authors problem]
    G --> R[105B solves it independently]
    R --> V{Server checks<br/>arithmetic, units,<br/>real-world limits}
    V -->|reject| G
    V --> L[105B writes en, te, hi]
    L --> C[Challenge]
    A --> STT[Saaras / Dictate]
    A --> TTS[Bulbul]
    A --> TR[Translate]
    A --> D[Document AI receipts]
    A --> VA[Voice Agents]
    A --> MA[Managed Agents]
    A --> P[Prism / Token Factory]
    C --> E[Reasoning check] --> SP[Skill passport]
```

The language model never decides correctness. The backend evaluates both solutions with bounded rational
arithmetic and requires exact agreement before a student sees a question.

## Product notes

A web app for students in Classes 5 to 10 that connects school concepts to everyday situations.

**Use your own numbers.** In Scan, crop a single receipt line showing multiple identical
items. Hide all personal details. After you explicitly send the crop, Sarvam Document AI
extracts quantity and line total. Confirm both numbers. Leave the goal empty for unit pricing
or enter a goal such as discounted unit price. An extra condition can be hypothetical.
The story may use a different item. Avoid personal information in the goal.

AI features require backend credentials. [Submission walkthrough and setup](docs/submission.md).
[Setup](#setup) · [Verification notes](docs/day3-demo.md) · [Scoring](docs/scoring-methodology.md)

**For evaluators:** see [Sarvam AI Integrations](#sarvam-ai-integrations) for endpoints, source
files, sample requests and reproduction steps.

## Demonstrate transfer across three settings

1. Open **Ask PRAYOGA** and ask for a unit rate on a bike trip. Solve the generated
   question and explain why you chose that operation.
2. After a verified explanation, predict what happens if one input changes.
   Move the slider to compare the original and new results, including the calculation.
   The experiment uses both stored solution expressions. It appears only when they
   agree on enough valid points. It explores the formula, not physical feasibility.
3. Choose a fresh setting, such as a train journey, or let Sarvam choose. Explain
   the method again. The count reflects independent explanations in distinct settings.
4. Choose **Plan my next steps** for an AI-generated observation task. A separate Sarvam
   review checks whether the two measurements fit the skill. Enter two distinct positive
   measurements to create a problem. The server checks the quantities and solves the problem.
5. Reopen the lesson in **Missions**. Check the skill passport in **Growth**. The baseline
   is the first attempted setting. Two additional real-world settings need correct first
   answers with verified methods and no help to demonstrate transfer. This is a practice
   indicator. It cannot establish retention or a causal learning gain.
   Slider movements never award mastery or send extra requests to Sarvam.

## Ask PRAYOGA

Say what you want to learn, for example "క్రికెట్ తో నాకు గణితం నేర్పించు" (teach me maths
with cricket). PRAYOGA then:

1. transcribes speech with Saaras and lets you edit the request
2. asks Sarvam 105B to invent the skill, setting, numbers, story, question and solution expression.
   A separate 105B call solves the visible problem without seeing the proposed expression.
   The backend evaluates both with bounded rational arithmetic and requires exact agreement.
   A third call creates English, Telugu and Hindi versions with hints and labels.
3. reads the question aloud (Bulbul) and takes a spoken or typed answer
4. gives hints for a wrong answer and asks how you worked it out for a right one
5. moves the same idea to a new setting, such as from cricket strike rate to a shop discount

If generation fails validation, the learner sees an error and can retry. No substitute
challenge is created. Discover generates one challenge at a time on request using the
same Studio pipeline. Other parts of the app still include authored exercises and
simulations. A language switch can show saved AI wording for the same values. **Read in another language**
makes an explicit Sarvam Translate call and displays the result beside the original.

The numeric verifier supports positive answers, arithmetic, exact square roots and cricket
overs. It rounds final results half up to two decimal places when necessary. It cannot
prove that the language, units or model interpretation are correct. Generation normally
takes three model calls. Invalid drafts can trigger up to three author attempts and
one localization retry. Legacy templates only reconstruct earlier saved Studio questions.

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

## Sarvam AI Integrations

PRAYOGA uses server-side Sarvam REST clients. The application keeps credentials out of the browser.
For browser voice practice, set the four SARVAM_VOICE_* values in backend/.env and restart the backend and frontend. Sign in and choose **Home → Talk to PRAYOGA → Start voice practice** on localhost or HTTPS.
See the [integration notes](docs/submission.md) for data handling, billing and verification limits.

| Official product | Model identifier  | REST endpoint                                    | Live status          |
|------------------|-------------------|--------------------------------------------------|----------------------|
| Sarvam 105B      | `sarvam-105b`     | `POST https://api.sarvam.ai/v2/chat/completions` | Verified 27 Dec 2026 |
| Saaras v4        | `saaras:v4`       | `POST https://api.sarvam.ai/speech-to-text`      | Verified 27 Dec 2026 |
| Bulbul v4 Flash  | `bulbul:v4-flash` | `POST https://api.sarvam.ai/text-to-speech`      | Verified 27 Dec 2026 |
| Sarvam Translate | `sarvam-translate:v1` | `POST https://api.sarvam.ai/translate` | EN → TE verified |
| Document AI | Sarvam Vision | `POST https://api.sarvam.ai/doc-ai/v1/job/extract` | Numeric extraction verified |
| Sarvam Prism | `sarvam-prism` | `POST /v2/systemone` | Live coaching strategy verified |
| Token Factory | `gemma4` | `POST /v2/chat/completions` | Live coaching in English, Telugu and Hindi |
| Dictate | Dictate | `POST /v2/dictate` | Tested with synthetic recordings |
| Content Studio | Dubbing | `POST /dubbing/jobs` | Two dubbed onboarding guides exported at build time |
| Managed Agents | Practice planner | `POST /v1/conversations`, `POST /v1/responses` | Live plan verified with configured agent |

Verification used real provider requests with synthetic test inputs on 27–28 December. Recognition
of children speaking in noisy rooms and translation quality across all targets remain unverified.
The full interface supports English, Telugu and Hindi. Additional languages are reading aids only.

* [Document AI implementation](backend/app/api/v1/documents.py) submits the cropped PNG,
  polls status and reads structured results. No raw photo or full receipt is stored by PRAYOGA.
* [Translate implementation](backend/app/services/ai/translation.py) rejects changed quantities.
* [Studio](backend/app/api/v1/studio.py) coordinates assessment, correction and transfer.

### How the spoken lesson works

```mermaid
sequenceDiagram
    actor S as Student
    participant P as PRAYOGA (Next.js + FastAPI)
    participant A as Saaras v4
    participant L as Sarvam 105B
    participant B as Bulbul v4 Flash
    S->>P: Speaks what they want to learn
    P->>A: WAV recording
    A-->>P: Transcript
    P->>L: Full request, grade and constraints
    L-->>P: Original problem and arithmetic expression
    P->>L: Solve visible question without expression
    L-->>P: Validity and second expression
    Note over P: Compute both exactly and reject disagreement
    P->>L: Localize verified problem and write hints
    L-->>P: Three language versions
    P->>B: Question text
    B-->>P: MP3 audio
    P-->>S: Question on screen and read aloud
    S->>P: Speaks an answer, then explains it
    P->>A: WAV recording
    A-->>P: Transcript
    Note over P: Code decides whether the answer is correct
    P->>L: Judge the explanation
    L-->>P: Status, score and feedback
    P->>B: Feedback text, when the student taps Listen
    B-->>P: MP3 audio
    P-->>S: Feedback, then the same idea in a new setting
```

The samples below come from real calls made through PRAYOGA's own code on 27 December 2026.
Keys and request IDs are replaced with placeholders, and long values are shortened.

### Sarvam 105B

| Item     | Detail |
|----------|--------|
| Purpose  | Understands the request, tells the server's problem as a story, reads its quantities back and judges explanations |
| Code     | [llm.py](backend/app/services/ai/llm.py) (API call), [intent.py](backend/app/services/studio/intent.py), [generator.py](backend/app/services/studio/generator.py), [tutor.py](backend/app/services/studio/tutor.py) |
| Guards   | Strict JSON schema; code computes the answer and correctness; invalid stories are retried, then rejected |
| Docs     | [Chat completions](https://docs.sarvam.ai/api-reference/chat/chat-completions-v2) |

Request (story generation, shortened):

```json
{
  "model": "sarvam-105b",
  "messages": [
    {"role": "system", "content": "You write maths word problems for Indian school students aged 10 to 15. Write only in Telugu, in Telugu script. ... never give or compute the answer; ..."},
    {"role": "user", "content": "Class 7. ... Setting: cricket.\nQuantities: runs scored by the batter = 10; balls faced by the batter = 20\n..."}
  ],
  "response_format": {
    "type": "json_schema",
    "json_schema": {"name": "Narrative", "strict": true, "schema": {"...": "title, story, question, hint1, hint2"}}
  },
  "temperature": 0.6,
  "max_tokens": 900,
  "reasoning_effort": null
}
```

Response (shortened):

```json
{
  "id": "<request-id>",
  "model": "sarvam-105b",
  "choices": [{
    "finish_reason": "stop",
    "message": {"role": "assistant", "content": "{\"title\": \"క్రికెట్ పరుగుల లెక్క\", \"story\": \"స్కూల్ మ్యాచ్‌లో ఒక బ్యాటర్ 20 బంతులను ఎదుర్కొని 10 పరుగులు చేశాడు.\", \"question\": \"బ్యాటర్ స్ట్రైక్ రేట్ ఎంత?\", ...}"}
  }],
  "usage": {"prompt_tokens": 263, "completion_tokens": 108}
}
```

### Saaras v4

| Item     | Detail |
|----------|--------|
| Purpose  | Turns spoken requests, answers and explanations into text in Telugu, Hindi or English |
| Code     | [stt.py](backend/app/services/ai/stt.py) (API call), [voice.py](backend/app/api/v1/voice.py) (`/voice/transcribe`), [use-recorder.ts](frontend/src/features/studio/use-recorder.ts) (16 kHz WAV) |
| Guards   | Server checks the real audio length (20 seconds at most) and size; recordings are not stored |
| Docs     | [Speech to text](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe) |

Request (multipart form):

```text
POST https://api.sarvam.ai/speech-to-text
api-subscription-key: <SARVAM_API_KEY>
Content-Type: multipart/form-data

file=answer.wav        (16 kHz mono WAV)
model=saaras:v4
mode=transcribe
language_code=te-IN
```

Response for a recording of "నా సమాధానం నూట ఇరవై ఐదు" (my answer is one hundred and twenty
five). PRAYOGA reads the number 125 from the transcript.

```json
{
  "request_id": "<request-id>",
  "transcript": "నా సమాధానం 125.",
  "language_code": "te-IN"
}
```

### Bulbul v4 Flash

| Item     | Detail |
|----------|--------|
| Purpose  | Reads questions, hints, explanations and tutor feedback aloud |
| Code     | [sarvam_tts.py](backend/app/services/sarvam_tts.py) (API call), [voice.py](backend/app/api/v1/voice.py) (`/voice/synthesize`), [speak-button.tsx](frontend/src/features/challenge/speak-button.tsx) |
| Voices   | `kavitha_te_narration` (Telugu), `ritu_hi_edtech` (Hindi), `ritu_en_edtech` (English) |
| Guards   | Reads only server-held content; no browser-voice or recorded fallback; audio cached in memory |
| Docs     | [Text to speech](https://docs.sarvam.ai/api-reference/text-to-speech/convert) |

Request:

```json
{
  "text": "స్కూల్ మ్యాచ్‌లో ఒక బ్యాటర్ 20 బంతులను ఎదుర్కొని 10 పరుగులు చేశాడు. బ్యాటర్ స్ట్రైక్ రేట్ ఎంత?",
  "language_code": "te-IN",
  "model": "bulbul:v4-flash",
  "speaker": "kavitha_te_narration",
  "pace": 1.15,
  "output_audio_codec": "mp3",
  "enable_preprocessing": true
}
```

Response:

```json
{
  "request_id": "<request-id>",
  "audios": ["<base64 MP3, about 150,000 characters>"]
}
```

### Reproduce the integrations

You need your own Sarvam API key with credits.

1. Follow [Setup](#setup) and start both servers.
2. Open <http://localhost:3000>, create a learner profile, pick a language and open
   **Ask PRAYOGA**.
3. Work through the steps below. The backend terminal prints one line per successful call,
   with Sarvam's request ID.

| In the app                          | Service                | Backend log line                           |
|-------------------------------------|------------------------|--------------------------------------------|
| Tap the mic and ask for a topic     | Saaras, Sarvam 105B    | `Sarvam STT ok` |
| The challenge appears               | Sarvam 105B            | `feature=generate_challenge`, `feature=verify_problem` |
| The question reads itself aloud     | Bulbul                 | `Sarvam TTS ok`                            |
| Say your answer                     | Saaras                 | `Sarvam STT ok`                            |
| After a right answer, explain it    | Dictate, Sarvam 105B   | Usage ledger for `dictate_method` and `evaluate_reasoning` |

Typing instead of speaking skips Saaras. To check Bulbul alone without a browser, run this from
`backend`. It makes three real calls:

```powershell
.venv\Scripts\python -m scripts.verify_sarvam_tts
```

Rate limits, error codes and validation rules are in
[Sarvam integration notes](docs/sarvam-integration.md).

## What works

* **Onboarding:** language, class, interests and goals with an optional warm-up
* **Ask PRAYOGA:** spoken or typed requests, personalized challenges, spoken answers,
  reasoning feedback, adaptive hints and transfer to a new setting with a concept journey
* **Challenges** use Sarvam to write and independently review quantitative problems.
  Backend arithmetic checks expression agreement. Older content stays available for saved history.
* **Listen** reads questions, hints, explanations and tutor feedback aloud.
* **Discover** creates an exercise on demand using profile interests or a chosen concept.
* **Growth** shows the first attempt per setting alongside the longer-term indicators.
* **Scan** supports receipt extraction and open-ended descriptions.
* **Missions** lists recent generated lessons, worked solutions and practice plans.
* **Profile:** language switching, light and dark themes, data deletion

## Not implemented

General-purpose object recognition, lessons from
textbook pages, community and family challenges, parent insights, real user accounts and
deployment. The Telugu and Hindi text has not yet been reviewed by native speakers.
Progress is tracked in [TASKS.md](TASKS.md).

## Architecture

```text
Browser (records 16 kHz WAV; never sees the API key)
  -> Next.js (App Router, TypeScript, Tailwind, shadcn/ui)
       rewrites /api/* to the backend
  -> FastAPI
       engines/   deterministic answer checking, scoring, narrative and audio checks
       content/   trilingual questions, objects, missions and problem templates
       services/  Sarvam 105B, Saaras and Bulbul clients, tutor, generator, usage limits
  -> SQLite (PostgreSQL supported by configuration, untested)
```

* The database stores student activity, generated challenges and a usage ledger with no
  prompts, transcripts or audio.
* Answer keys stay on the server until the student solves a question or asks to see them.
* Bearer tokens are hashed on the server and kept in browser storage. Profiles include nickname, class, interests, language and goals.

## Setup

You need Python 3.11 or later, [uv](https://docs.astral.sh/uv/), Node.js 20.9 or later, and
a Sarvam API key for new challenges. Without credentials the app reports that generation is unavailable.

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

Open <http://localhost:3000> and create a learner profile.

### 3. Verify Sarvam (optional)

From `backend`, this makes three real calls, which use a little credit:

```powershell
.venv\Scripts\python -m scripts.verify_sarvam_tts
```

## Configuration

See [.env.example](.env.example).

| Variable         | Where    | Purpose                                                  |
|------------------|----------|----------------------------------------------------------|
| `SARVAM_API_KEY` | backend  | All Sarvam calls                                         |
| `AI_*`           | backend  | Feature flags, timeouts and credit limits                |
| `DATABASE_URL`   | backend  | PostgreSQL URL; empty means SQLite                       |
| `CORS_ORIGINS`   | backend  | Only needed if a browser calls the API directly          |
| `BACKEND_URL`    | frontend | Proxy target for `/api/*`; set it before `npm run build` |

Microphone access needs `localhost` or HTTPS.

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

AI calls have per-session and application-wide limits, but anyone can start a new
session, so a public instance could still use up the daily allowance. The limits are not a
billing cap. Real child accounts would also need parental consent, proper authentication and
session expiry.

## Documentation

* [Architecture](docs/architecture.md)
* [API contracts](docs/api-contracts.md)
* [Scoring methodology](docs/scoring-methodology.md)
* [Sarvam integration](docs/sarvam-integration.md)
* [Day 3 demo script](docs/day3-demo.md)
* [Demo script](docs/demo-script.md)
