# Day 3 priority evaluation (historical baseline)

This predates the Studio changes. See [current verification](day3-demo.md).

FastAPI TestClient, temporary SQLite database, sarvam-105b. The isolated usage ledger recorded 11 provider requests. Both prompts used controlled quantities of 100 runs and 80 balls. The model interpreted the prompts and generated the stories. Language was selected explicitly. Each reasoning trial used a separate challenge ID with identical content and separate answer and explanation fields.

| Case | Observation | Scope |
|---|---|---|
| TC01 | Teach me percentages using cricket produced a school cricket strike-rate question | Live AI |
| TC05 | నాకు cricket ద్వారా percentages నేర్పించు mapped to percentages and cricket, with a Telugu strike-rate question | Live AI |
| TC09 | నూట ఇరవై ఐదు parsed as 125 | Transcript only, microphone and Saaras pending |
| TC29 | Correct method verified three times, 95 each time. One feedback message was replaced by generic text | Live AI |
| TC30 | Guess marked insufficient_evidence with no score | Local rules |
| TC31 | Correct number, addition flagged as misconception, score 0. Next action was transfer_challenge | Live AI |
| TC32 | Wrong answer 80, reversed ratio detected, score 20, retry with hint | Live AI |
| TC43 | Academic 100%, familiar 0%, gap 100 points. Transfer withheld after two records | Scoring engine only |
| TC53 | Same ID and quantities across English, Hindi, Telugu and English. Answer 125 accepted after switching back | API only |

Review whether TC31 should invite a corrected explanation before transfer. The current response asks a guiding question while returning the full solution.

Run the offline suite from backend with python -m pytest -q. 106 tests passed including 19 new checks. TC19–28 passed at formula level. TC26 converted 12.3 overs to 75 balls. TC27 used a base price of 100 and derived 28% from the remaining 72. TC09–15 cover transcript extraction only.

These results do not establish population accuracy, end-to-end voice quality, browser behavior, security clearance or three completed journeys. Remaining manual checks include the consent-based stranger test with an unfamiliar participant. Push and checkpoint submission pending.
