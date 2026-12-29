"""Ask PRAYOGA tests. Sarvam is faked at the HTTP transport; the key below is not real."""

import io
import json
import re
import wave
from base64 import b64encode

import httpx
import pytest

from app.core.config import Settings
from app.core.database import SessionLocal
from app.core.errors import AIError
from app.engines.narrative import narrative_problems
from app.engines.spoken_numbers import extract_numbers
from app.main import app
from app.models import GeneratedChallenge
from app.services.ai.client import SarvamClient
from app.services.ai.deps import get_ai_settings, get_llm, get_stt
from app.services.ai.llm import SarvamLLMService
from app.services.ai.stt import SarvamSTTService
from app.services.challenges import calculation_for
from app.services.usage import single_flight

KEY = "test-key-not-real"


class FakeSarvam:
    """Answers chat and speech-to-text requests the way the real API shapes them."""

    def __init__(self):
        self.requests: list[httpx.Request] = []
        self.disagree = False
        self.narrative_suffix = ""
        self.assessment = {"reasoning_status": "verified", "reasoning_score": 90, "misconception": "",
                           "feedback": "Nice method!"}
        self.intent = {"is_learning_request": True, "concept": "percentages", "context": "cricket"}
        self.transcript = "నా సమాధానం నూట ఇరవై ఐదు"
        self.error: Exception | httpx.Response | None = None

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if isinstance(self.error, Exception):
            raise self.error
        if self.error is not None:
            return self.error
        if request.url.path == "/speech-to-text":
            return httpx.Response(200, json={"request_id": "stt-1", "transcript": self.transcript,
                                             "language_code": "te-IN"})
        if request.url.path == "/v2/dictate":
            return httpx.Response(200, json={"text": "I divided the total.", "language_code": "en-IN"})
        if request.url.path == "/v2/systemone":
            return httpx.Response(200, json={"answers": {"units": {"noul": 0.91}}})
        if request.url.path == "/v1/conversations":
            return httpx.Response(201, json={"id": "test-session"})
        if request.url.path == "/v1/responses":
            event = json.dumps({"type": "text-delta", "delta": "Try another setting tomorrow."})
            return httpx.Response(200, text="data: " + event + "\n\ndata: [DONE]\n")
        body = json.loads(request.content)
        if body["model"] == "gemma4":
            question = getattr(self, "prompt", "What does the denominator represent?")
            return httpx.Response(200, json={"choices": [{"message": {"content": question}, "finish_reason": "stop"}]})

        name = body["response_format"]["json_schema"]["name"]
        user = body["messages"][1]["content"]
        content = {"MissionReview": lambda: dict(reason="ok", compatible=getattr(self, "compatible", True), safe=True),
                   "Roadmap": lambda: dict(
                       focus="Check which quantity you are sharing.",
                       practice="Compare the cost of materials per metre.",
                       measure_a="Pages", measure_b="Chapters",
                       mission="Count pages and chapters in a book and report both totals."),
                   "Intent": lambda: self.intent, "Assessment": lambda: self.assessment,
                   "Problem": lambda: self.problem(json.loads(user)),
                   "Review": lambda: dict(valid=True, input_units=self.units,
                                          expression="96 * 12" if self.disagree else self.expression),
                   "Versions": self.versions}[name]()
        return httpx.Response(200, json={
            "id": "chat-1",
            "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(content, ensure_ascii=False)}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5},
        })

    def problem(self, data):
        skill = data.get("concept", "density")
        options = [ "cricket", "shopping", "mobile", "travel", "gardening"]
        setting = data.get("context") or next(x for x in options if x not in data.get("locked", {}).get("avoid", []))
        self.percentage = skill.startswith("percentage")
        self.units = ["item", "item"] if self.percentage else ["item", "person"]
        if self.percentage:
            self.expression = "96 / 1200 * 100"
            return dict(concept=skill, context=setting, academic=False,
                        story=f"In {setting}, 96 of 1200 items were used." + self.narrative_suffix,
                        question="What percentage were used?", expression=self.expression, unit="%")
        self.expression = "96 / 12"
        return dict(concept=skill, context=setting, academic=setting == "school",
                    story=f"A group in {setting} shared 96 items among 12 people." + self.narrative_suffix,
                    question="How many per person?", expression=self.expression, unit="items")

    def versions(self):
        def wording(story, question):
            return dict(topic="Sharing", setting="School", title="AI story", story=story,
                        question=question, hint1="Think about sharing.", hint2="Divide equally.",
                        labels=["Items", "People"])
        if self.percentage:
            return {"en": wording("Used", "What percentage?"),
                    "te": wording("మొత్తం 1200 వస్తువులలో 96 వాడారు.", "ఎన్ని శాతం వాడారు?"),
                    "hi": wording("कुल 1200 वस्तुओं में से 96 इस्तेमाल की गईं।", "कितने प्रतिशत इस्तेमाल हुए?")}
        return {"en": wording("Sharing", "How many?"),
                "te": wording("మొత్తం 96 వస్తువులు 12 మందికి సమానంగా పంచాలి", "ఒక్కొక్కరికి ఎన్ని వస్తువులు?"),
                "hi": wording("कुल 96 वस्तुएँ 12 लोगों में बराबर बाँटनी हैं", "प्रत्येक व्यक्ति को कितनी वस्तुएँ?")}


@pytest.fixture
def sarvam():
    fake = FakeSarvam()
    fake.overrides = {"sarvam_api_key": KEY, "ai_app_requests_per_minute": 10_000, "ai_daily_request_limit": 100_000,
                      "ai_daily_llm_limit": 100_000, "ai_daily_stt_limit": 100_000, "ai_daily_tts_limit": 100_000}

    def settings():
        return Settings(**fake.overrides)

    async def no_sleep(_):
        return None

    def client():
        return SarvamClient(settings(), transport=httpx.MockTransport(fake.handler), sleep=no_sleep)

    app.dependency_overrides[get_ai_settings] = settings
    app.dependency_overrides[get_llm] = lambda: SarvamLLMService(client())
    app.dependency_overrides[get_stt] = lambda: SarvamSTTService(client())
    yield fake
    app.dependency_overrides.clear()


def generate(client, headers, **body):
    response = client.post("/api/v1/challenges/generate", json=body, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def answer_of(challenge_id: str) -> float:
    with SessionLocal() as db:
        row = db.get(GeneratedChallenge, challenge_id)
        return calculation_for(row.scene_id, row.params).value()


def evaluate(client, headers, challenge_id, **body):
    response = client.post(f"/api/v1/challenges/{challenge_id}/evaluate", json=body, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


@pytest.mark.parametrize("helped", [True, False])
def test_transfer_uses_learner_choice_and_prior_evidence(client, student, sarvam, helped):
    q = generate(client, student, concept="unit-rates", context="school")["challenge"]
    path = f"/api/v1/challenges/{q['id']}"
    if helped:
        incorrect = evaluate(client, student, q["id"], answer="7")
        assert incorrect["experiments"] == []
    result = evaluate(client, student, q["id"], answer="8", explanation="I divided the items by the people")
    assert result["experiments"]
    count = len(sarvam.requests)
    assert client.post(path + "/transfer", headers=student, json={"setting": "x"*81}).status_code == 422
    assert len(sarvam.requests) == count
    moved = client.post(path + "/transfer", headers=student, json={"setting": "cricket"})
    assert moved.status_code == 200
    prompt = json.loads(json.loads(sarvam.requests[count].content)["messages"][1]["content"])
    assert "cricket" in prompt["request"]
    assert ("simpler application" if helped else "independently") in prompt["request"]
    assert prompt["locked"]["concept"] == "unit-rates"
    assert "school" in prompt["locked"]["avoid"]


def test_generation_uses_validated_sarvam_story_and_server_answer(client, student, sarvam):
    result = generate(client, student, concept="percentages", context="cricket", language="te-IN")
    challenge = result["challenge"]
    assert (challenge["source"], challenge["context_key"], challenge["title"]) == ("ai", "cricket", "AI story")
    assert result["ai_error"] is None
    assert {g["key"] for g in challenge["givens"]} == {"0", "1"}
    sent = sarvam.requests[0]
    assert str(sent.url) == "https://api.sarvam.ai/v2/chat/completions"
    body = json.loads(sent.content)
    assert body["model"] == "sarvam-105b" and body["reasoning_effort"] is None
    assert body["response_format"]["json_schema"]["strict"] is True
    assert "answer" not in body["messages"][1]["content"].lower()


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        (lambda f: setattr(f, "narrative_suffix", " 999"), "validation_failed"),
        (lambda f: setattr(f, "error", httpx.Response(200, json={"choices": []})), "invalid_response"),
        (lambda f: setattr(f, "error", httpx.ReadTimeout("slow")), "timeout"),
        (lambda f: f.overrides.update(sarvam_api_key=""), "not_configured"),
    ],
)
def test_bad_or_unavailable_ai_creates_no_challenge(client, student, sarvam, change, reason):
    change(sarvam)
    result = client.post("/api/v1/challenges/generate", headers=student,
                         json={"concept": "unit-rates", "context": "shopping"})
    assert result.status_code >= 400
    assert result.json()["code"] == reason
    assert "challenge" not in result.json()


def test_wrong_answer_gives_hint_even_if_the_model_says_verified(client, student, sarvam):
    challenge = generate(client, student, concept="percentages", context="cricket")["challenge"]
    wrong = answer_of(challenge["id"]) + 7
    sarvam.assessment["feedback"] = f"The answer is {answer_of(challenge['id']):g}."
    result = evaluate(client, student, challenge["id"], answer=f"{wrong:g}", explanation="I divided runs by balls")
    assert result["answer_correct"] is False
    assert (result["next_action"], result["hint_required"]) == ("retry_with_hint", True)
    assert f"{answer_of(challenge['id']):g}" not in result["feedback"]
    assert result["explanation"] is None


def test_answer_then_explanation_records_reasoning_and_unlocks_transfer(client, student, sarvam):
    challenge = generate(client, student, concept="percentages", context="cricket")["challenge"]
    answer = answer_of(challenge["id"])
    first = evaluate(client, student, challenge["id"], answer=f"నా సమాధానం {answer:g}")
    assert (first["answer_correct"], first["next_action"]) == (True, "explain_reasoning")
    assert first["answer_heard"] == answer
    assert first["experiments"] == []
    second = evaluate(client, student, challenge["id"], explanation="I divided runs by balls and multiplied by 100")
    assert (second["reasoning_status"], second["reasoning_score"]) == ("verified", 90)
    assert second["next_action"] == "transfer_challenge" and second["explanation"]
    assert [s["index"] for s in second["experiments"]] == [0, 1]

    transfer = client.post(f"/api/v1/challenges/{challenge['id']}/transfer", headers=student).json()
    moved = transfer["challenge"]
    assert moved["concept"]["id"] == "percentages" and moved["context_key"] != "cricket"
    assert moved["context_type"] == "unfamiliar"
    steps = {s["context"]: s["status"] for s in transfer["journey"]["steps"]}
    assert steps["cricket"] == "solved" and steps[moved["context_key"]] == "new"

    growth = client.get("/api/v1/growth", headers=student).json()
    percentages = next(c for c in growth["concepts"] if c["concept"]["id"] == "percentages")
    assert percentages["reasoning_quality"] == 90


def test_guess_is_never_scored_and_two_numbers_ask_for_clarification(client, student, sarvam):
    challenge = generate(client, student, concept="percentages", context="cricket")["challenge"]
    unclear = evaluate(client, student, challenge["id"], answer="40 or 60")
    assert (unclear["next_action"], unclear["answer_correct"]) == ("clarify_answer", None)
    before = len(sarvam.requests)
    guessed = evaluate(client, student, challenge["id"], answer=f"{answer_of(challenge['id']):g}",
                       explanation="I just made a lucky guess")
    assert (guessed["reasoning_status"], guessed["reasoning_score"]) == ("insufficient_evidence", None)
    assert len(sarvam.requests) == before


def test_language_switch_uses_saved_versions_without_new_ai_calls(client, student, sarvam):
    challenge = generate(client, student, concept="percentages", context="cricket", language="en-IN")["challenge"]
    calls = len(sarvam.requests)
    profile = client.get("/api/v1/profile", headers=student).json()
    assert client.put("/api/v1/profile", json={**profile, "language": "hi-IN"}, headers=student).status_code == 200
    hindi = client.get(f"/api/v1/challenges/{challenge['id']}", headers=student).json()
    assert hindi["source"] == "ai" and re.search("[\u0900-\u097f]", hindi["question"])
    assert len(sarvam.requests) == calls


def test_generated_challenges_are_private_to_their_student(client, student, sarvam, enrollment):
    challenge = generate(client, student, concept="percentages")["challenge"]
    other = client.post("/api/v1/onboarding", json=enrollment).json()["token"]
    headers = {"Authorization": f"Bearer {other}"}
    assert client.get(f"/api/v1/challenges/{challenge['id']}", headers=headers).status_code == 404
    assert client.post(f"/api/v1/challenges/{challenge['id']}/evaluate", json={"answer": "1"},
                       headers=headers).status_code == 404


def test_session_rate_limit_counts_learner_actions(client, student, sarvam):
    sarvam.overrides["ai_max_requests_per_minute"] = 2
    for _ in range(2):
        response = client.post("/api/v1/ask/understand", json={"text": "teach me cricket maths"}, headers=student)
        assert response.json()["source"] == "ai"
    limited = client.post("/api/v1/ask/understand", json={"text": "teach me cricket maths"}, headers=student).json()
    assert limited["code"] == "rate_limited"


def test_daily_service_limit_blocks_transcription(client, student, sarvam):
    sarvam.overrides["ai_daily_stt_limit"] = 0
    response = transcribe(client, student, wav(1.0))
    assert (response.status_code, response.json()["code"]) == (429, "daily_limit")
    assert sarvam.requests == []


def test_off_topic_requests_are_declined(client, student, sarvam):
    sarvam.intent = {"is_learning_request": False, "concept": "unspecified", "context": "unspecified"}
    response = client.post("/api/v1/ask/understand", json={"text": "tell me a secret"}, headers=student)
    assert (response.status_code, response.json()["code"]) == (422, "off_topic")


def test_duplicate_requests_are_rejected_while_one_is_running():
    with single_flight("generate", "p1"):
        with pytest.raises(AIError) as error, single_flight("generate", "p1"):
            pass
        assert error.value.status_code == 409
    with single_flight("generate", "p1"):
        pass


def wav(seconds: float, rate: int = 16000, channels: int = 1) -> bytes:
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as audio:
        audio.setnchannels(channels)
        audio.setsampwidth(2)
        audio.setframerate(rate)
        audio.writeframes(b"\x00\x00" * channels * int(rate * seconds))
    return buffer.getvalue()


def transcribe(client, headers, audio, language="te-IN"):
    return client.post("/api/v1/voice/transcribe", files={"file": ("a.wav", audio, "audio/wav")},
                       data={"language": language}, headers=headers)


def test_dictate_method_is_editable_and_does_not_submit(client, student, sarvam):
    r = client.post("/api/v1/voice/transcribe", files={"file": ("answer.wav", wav(1), "audio/wav")},
                    data={"mode": "dictate", "language": "en-IN"}, headers=student)
    assert r.json()["transcript"] == "I divided the total."
    assert [req.url.path for req in sarvam.requests] == ["/v2/dictate"]


def test_coach_is_optional_and_counts_as_help(client, student, sarvam):
    q = generate(client, student, concept="unit-rates", context="school")["challenge"]
    path = "/api/v1/challenges/" + q["id"]
    assert client.post(path + "/coach", headers=student).status_code == 409
    assert client.post(path + "/plan", headers=student).status_code == 409
    evaluate(client, student, q["id"], answer="8")
    assert "denominator" in client.post(path + "/coach", headers=student).json()["text"]
    prism, gemma = sarvam.requests[-2:]
    assert prism.url.path == "/v2/systemone" and json.loads(gemma.content)["model"] == "gemma4"
    evaluate(client, student, q["id"], explanation="I divided the items among the people")
    data = client.get("/api/v1/concepts/unit-rates/journey", headers=student).json()
    assert data["steps"][0]["method"] == "assisted"
    assert client.post(path + "/coach", headers=student).status_code == 409


@pytest.mark.parametrize("prompt", ["You get 8 items.", "https://example.org", "उत्तर क्या है?", ""])
def test_coach_rejects_leaks_and_bad_language(client, student, sarvam, prompt):
    q = generate(client, student, concept="unit-rates", context="school")["challenge"]
    evaluate(client, student, q["id"], answer="7")
    sarvam.prompt = prompt
    response = client.post("/api/v1/challenges/" + q["id"] + "/coach", headers=student)
    assert response.json()["code"] == "invalid_response"


def test_plan_sends_only_aggregate_evidence(client, student, sarvam):
    sarvam.overrides["sarvam_planner_id"] = "test-agent"
    q = generate(client, student, concept="unit-rates", context="school")["challenge"]
    evaluate(client, student, q["id"], answer="8", explanation="I divided items by people")
    response = client.post("/api/v1/challenges/" + q["id"] + "/plan", headers=student)
    assert response.json()["text"] == "Try another setting tomorrow."
    turn = sarvam.requests[-1]
    assert turn.url.host == "chat.sarvamclaw.sarvam.ai"
    assert "api-subscription-key" not in turn.headers
    brief = json.loads(json.loads(turn.content)["message"]["parts"][0]["text"])
    assert brief == {"skill": "unit-rates", "language": "English", "independent_settings": 1, "assisted_settings": 0}


def test_transcription_reads_the_spoken_number(client, student, sarvam):
    response = transcribe(client, student, wav(2.0))
    assert response.status_code == 200, response.text
    assert response.json() == {"transcript": sarvam.transcript, "language": "te-IN", "number": 125.0,
                               "ambiguous": False}
    assert b"saaras:v4" in sarvam.requests[0].content


@pytest.mark.parametrize(
    ("audio", "code"),
    [(b"not audio", "unsupported_audio"), (wav(25), "audio_too_long"), (wav(0.1), "audio_too_short"),
     (wav(1.0, channels=2), "unsupported_audio")],
    ids=["not-wav", "too-long", "too-short", "stereo"],
)
def test_invalid_audio_never_reaches_sarvam(client, student, sarvam, audio, code):
    response = transcribe(client, student, audio)
    assert response.json()["code"] == code
    assert sarvam.requests == []


@pytest.mark.parametrize(
    ("text", "numbers"),
    [
        ("నా సమాధానం నూట ఇరవై ఐదు", [125]),
        ("ఇరవైఐదు", [25]),
        ("एक सौ पच्चीस रुपये", [125]),
        ("one hundred and twenty five", [125]),
        ("బదులు ₹12.50 అవుతుంది", [12.5]),
        ("दो हज़ार पाँच सौ", [2500]),
        ("twelve point five", [12.5]),
        ("నాకు తెలియదు", []),
        ("40 or 60", [40, 60]),
    ],
)
def test_spoken_numbers(text, numbers):
    assert extract_numbers(text) == numbers


def test_narrative_validator_rejects_leaked_answer_and_wrong_script():
    fields = {"title": "T", "story": "A has 40 and 5.", "question": "What is it?", "hint1": "h", "hint2": "h"}
    assert narrative_problems(fields, "en-IN", {40, 5}, set(), 8) == []
    assert narrative_problems({**fields, "hint2": "It is 8."}, "en-IN", {40, 5}, set(), 8)
    assert narrative_problems(fields, "te-IN", {40, 5}, set(), 8)


def test_speak_only_allows_server_content_the_student_may_see(client, student, sarvam):
    from app.services.sarvam_tts import SarvamTextToSpeechService, clear_cache, get_tts_service

    clear_cache()
    spoken = []

    def handler(request):
        spoken.append(json.loads(request.content)["text"])
        return httpx.Response(200, json={"request_id": "t", "audios": [b64encode(b"mp3").decode()]})

    app.dependency_overrides[get_tts_service] = lambda: SarvamTextToSpeechService(
        KEY, transport=httpx.MockTransport(handler))
    challenge = generate(client, student, concept="percentages", context="cricket", language="en-IN")["challenge"]

    def speak(**body):
        return client.post("/api/v1/voice/synthesize",
                           json={"challenge_id": challenge["id"], "language": "en-IN", **body}, headers=student)

    assert speak().status_code == 200
    assert challenge["question"].rstrip(".?") in spoken[0]
    assert speak(part="explanation").status_code == 409
    assert speak(part="hint").status_code == 409
    client.post(f"/api/v1/challenges/{challenge['id']}/hint", headers=student)
    assert speak(part="hint").status_code == 200
    clear_cache()


@pytest.mark.parametrize("sign", ["-", "−", "minus ", "మైనస్ ", "माइनस "])
def test_signed_answer_never_becomes_positive(client, student, sarvam, sign):
    q = generate(client, student, concept="percentages", context="cricket")["challenge"]
    answer = f"{answer_of(q['id']):g}"
    result = evaluate(client, student, q["id"], answer=sign + answer)
    assert result["next_action"] == "clarify_answer"
    assert result["answer_correct"] is None


def test_repair_wrong_method_does_not_replace_first_evidence(client, student, sarvam):
    q = generate(client, student, concept="percentages", context="cricket")["challenge"]
    sarvam.assessment.update(reasoning_status="misconception_detected", reasoning_score=0,
                             misconception="addition", feedback="Which operation gives a rate?")
    first = evaluate(client, student, q["id"], answer=str(answer_of(q["id"])), explanation="I added them")
    assert first["next_action"] == "explain_reasoning" and not first["explanation"]
    assert not first["experiments"]
    sarvam.assessment.update(reasoning_status="verified", reasoning_score=96, feedback="Good correction!")
    second = evaluate(client, student, q["id"], explanation="runs/balls*100")
    assert second["next_action"] == "transfer_challenge"
    assert "Which operation gives a rate?" in sarvam.requests[-1].content.decode()
    data = client.get("/api/v1/mastery", headers=student).json()
    pct = next(x for x in data if x["concept"]["id"] == "percentages")
    assert pct["practical_accuracy"] == pct["reasoning_quality"] == 0
    path = "/api/v1/challenges/" + q["id"]
    resumed = client.get(path + "/resume", headers=student).json()
    assert resumed["solution"] and not resumed["explain"] and resumed["gap"] == "addition"
    assert client.get("/api/v1/skills/passport", headers=student).json()[0]["baseline"]["outcome"] == "assisted"
    index = len(sarvam.requests)
    client.post(path + "/transfer", headers=student, json={})
    design = json.loads(json.loads(sarvam.requests[index].content)["messages"][1]["content"])
    assert design["prior_possible_misconception"] == "addition"
    assert design["difficulty"] == 1


@pytest.mark.parametrize("verified", [0, 1, 2])
def test_five_stop_transfer(client, student, sarvam, verified):
    result = generate(client, student, concept="unit-rates", context="school")
    for i, setting in enumerate(["school", "cricket", "shopping", "mobile", "travel"]):
        q = result["challenge"]
        assert q["context_key"] == setting
        reason = "I divided total by count" if i >= 5 - verified else "I guessed it"
        response = evaluate(client, student, q["id"], answer=str(answer_of(q["id"])), explanation=reason)
        if reason == "I guessed it":
            assert response["next_action"] == "explain_reasoning"
        result = client.post(f"/api/v1/challenges/{q['id']}/transfer", headers=student).json()
    data = client.get("/api/v1/mastery", headers=student).json()
    rates = next(x for x in data if x["concept"]["id"] == "unit-rates")
    assert rates["context_diversity"] == rates["evidence_count"] == 5
    assert (rates["transfer_score"] is not None) == (verified == 2)
    assert result["challenge"]["context_key"] == "gardening"
    passport = client.get("/api/v1/skills/passport", headers=student).json()[0]
    assert passport["independent"] == verified
    assert passport["demonstrated"] == (verified == 2)
    assert len(passport["checks"]) == 4


def test_open_skill_and_blind_review(client, student, sarvam):
    q = generate(client, student, request="Teach density through pottery")["challenge"]
    assert q["concept"]["id"] == "density"
    assert b"Teach density through pottery" in sarvam.requests[0].content
    assert b"expression" not in json.loads(sarvam.requests[1].content)["messages"][1]["content"].encode()
    assert answer_of(q["id"]) == 8
    evaluate(client, student, q["id"], answer="8", explanation="I divided the two quantities")
    assert any(x["concept"]["id"] == "density" for x in client.get("/api/v1/mastery", headers=student).json())


def test_conflicting_review_blocks_creation(client, student, sarvam):
    sarvam.disagree = True
    response = client.post("/api/v1/challenges/generate", headers=student, json={"request": "Teach density"})
    assert response.json()["code"] == "validation_failed"


def test_localization_rejects_repeated_quantity(client, student, sarvam):
    versions = sarvam.versions

    def repeat_quantity():
        result = versions()
        result["te"]["question"] += " 96"
        return result

    sarvam.versions = repeat_quantity
    response = client.post("/api/v1/challenges/generate", headers=student, json={"request": "Teach sharing"})
    assert response.status_code == 502
    assert response.json()["code"] == "validation_failed"
    assert len(sarvam.requests) == 8  # one fresh problem, then stop to protect credits
    with SessionLocal() as db:
        assert not db.query(GeneratedChallenge).filter_by(profile_id=client.get(
            "/api/v1/profile", headers=student
        ).json()["id"]).all()


def test_translation_rejects_number_changes_and_uses_server_content(client, student, sarvam, monkeypatch):
    q = generate(client, student, concept="unit-rates", context="school")["challenge"]
    url = f"/api/v1/challenges/{q['id']}/translate"
    body = {"source": "en-IN", "target": "te-IN"}
    translated = []

    async def mock_post(self, path, json):
        assert path == "/translate" and q["context"] in json["input"]
        assert json["model"] == "sarvam-translate:v1"
        return httpx.Response(200, json={"translated_text": translated[0] + json["input"]})

    monkeypatch.setattr(SarvamClient, "post", mock_post)
    translated.append("99999 ")
    assert client.post(url, headers=student, json=body).status_code == 502
    translated[0] = "ప్రశ్న "
    assert client.post(url, headers=student, json=body).json()["language"] == "te-IN"


def test_receipt_requires_valid_line_and_uses_corrected_values(client, student, sarvam):
    for receipt in [{"count": 0, "total": 96}, {"count": 3, "total": 10}, {"count": 5, "total": -1}]:
        response = client.post("/api/v1/challenges/generate", headers=student, json={"receipt": receipt})
        assert response.status_code == 422
    assert not sarvam.requests
    q = generate(client, student, receipt={"count": 12, "total": 96})["challenge"]
    assert q["context_key"] == "shopping" and q["source"] == "ai"
    assert answer_of(q["id"]) == 8


def test_document_flow(client, student, sarvam, monkeypatch):
    import struct
    import zlib

    def chunk(kind, payload):
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))

    async def no_wait(_):
        return None

    async def provider(self, method, path, **kwargs):
        if method == "POST":
            assert path.endswith("/extract")
            assert b"metadata" not in kwargs["files"]["file"][1]
            return httpx.Response(201, json={"job_id": "job_123"})
        if path.endswith("/status"):
            return httpx.Response(200, json={"status": "completed"})
        assert path.endswith("/results")
        return httpx.Response(200, json={"result": {"count": 12, "total": 96, "name": "ignored"}})

    monkeypatch.setattr("app.api.v1.documents.asyncio.sleep", no_wait)
    monkeypatch.setattr(SarvamClient, "request", provider)
    raw = bytes.fromhex("89504e470d0a1a0a") + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
    raw += chunk(b"tEXt", b"metadata") + chunk(b"IDAT", zlib.compress(bytes(4))) + chunk(b"IEND", b"")
    for data, code in [(raw[:-1], 422), (b"wrong format", 422), (raw, 200)]:
        response = client.post("/api/v1/discover/receipt", headers=student,
                               files={"file": ("receipt.png", data, "image/png")})
        assert response.status_code == code
    assert response.json() == {"count": 12, "total": 96}


def test_tutor_failure_does_not_penalize_learner(client, student, sarvam):
    q = generate(client, student, concept="unit-rates", context="travel")["challenge"]
    sarvam.error = httpx.ReadTimeout("slow")
    r = evaluate(client, student, q["id"], answer=str(answer_of(q["id"])), explanation="distance/time")
    assert r["ai_error"] == "timeout" and r["reasoning_score"] is None
    assert r["next_action"] == "explain_reasoning"
    sarvam.error = None
    assert evaluate(client, student, q["id"], explanation="distance/time")["reasoning_status"] == "verified"
    rates = client.get("/api/v1/concepts/unit-rates/journey", headers=student).json()
    assert next(s for s in rates["steps"] if s["context"] == "travel")["method"] == "independent"


def test_resume_roadmap_privacy_and_caching(client, student, sarvam, enrollment):
    lesson = generate(client, student, request="How do things get shared?")["challenge"]
    path = "/api/v1/challenges/" + lesson["id"]
    assert not client.get(path + "/resume", headers=student).json()["solution"]
    evaluate(client, student, lesson["id"], answer="8")
    assert client.get(path + "/resume", headers=student).json()["explain"]
    assert client.post(path + "/roadmap", headers=student).status_code == 409
    evaluate(client, student, lesson["id"], explanation="Divide the total by the number of people")
    result = client.get(path + "/resume", headers=student).json()
    assert result["solution"] and result["experiments"] and not result["explain"]
    calls = len(sarvam.requests)
    for _ in range(2):
        assert client.post(path + "/roadmap", headers=student).json()["mission"].startswith("Count")
    assert len(sarvam.requests) == calls + 2
    other = {"Authorization": "Bearer " + client.post("/api/v1/onboarding", json=enrollment).json()["token"]}
    assert client.get(path + "/resume", headers=other).status_code == 404
    assert client.get("/api/v1/skills/passport", headers=other).json() == []
    assert client.get("/api/v1/skills/recent", headers=other).json() == []
    assert client.post(path + "/roadmap", headers=other).status_code == 404


def test_observed_mission(client, student, sarvam):
    first = generate(client, student, concept="unit-rates", context="school")["challenge"]
    path = "/api/v1/challenges/" + first["id"] + "/transfer"
    calls = len(sarvam.requests)
    assert client.post(path, headers=student, json={"observations": "one item"}).status_code == 422
    assert len(sarvam.requests) == calls
    assert client.post(path, headers=student, json={"observations": "6 m and 24 sec"}).status_code == 502
    assert client.post(path, headers=student, json={"observations": "96 items and 12 people"}).status_code == 200
    assert any(r["field"] for r in client.get("/api/v1/skills/recent", headers=student).json())


def test_whole_overs_normalization():
    from app.services.studio.generator import Problem, normalize_overs, solve

    p = Problem(concept="rate", context="cricket", story="96 runs in 12 overs", question="Rate?",
                expression="96 / overs(12)", unit="runs per over", academic=False)
    assert normalize_overs(p.expression, p) == "96 / 12"
    p.story = "100 runs in 12.3 overs"
    assert normalize_overs("100 / overs(12.3)", p) == "100 / overs(12.3)"
    assert solve("100 / overs(12.3)", [100, 12.3], p) == 8
    with pytest.raises(ValueError):
        solve("100 / 12.3", [100, 12.3], p)


def test_incompatible_mission_blocked(client, student, sarvam):
    lesson = generate(client, student, request="Learn sharing")["challenge"]
    evaluate(client, student, lesson["id"], answer="8", explanation="Divide the total by the number of people")
    sarvam.compatible = False
    path = "/api/v1/challenges/" + lesson["id"] + "/roadmap"
    assert client.post(path, headers=student).status_code == 502
    sarvam.compatible = True
    assert client.post(path, headers=student).status_code == 200


def test_optional_presets_and_unguided_skill(client, enrollment, sarvam):
    enrollment["profile"]["interests"] = []
    response = client.post("/api/v1/onboarding", json=enrollment)
    assert response.status_code == 201
    headers = {"Authorization": "Bearer " + response.json()["token"]}
    assert generate(client, headers, request="Teach pottery density")["challenge"]["source"] == "ai"


def test_receipt_goal_preserves_observed_values(client, student, sarvam):
    q = generate(client, student, receipt={"total": 96, "count": 12, "goal": "unit cost"})["challenge"]
    assert answer_of(q["id"]) == 8
    data = json.loads(json.loads(sarvam.requests[0].content)["messages"][1]["content"])
    assert "unit cost" in data["request"] and "96" in data["request"]
    changed = {"receipt": {"total": 105, "count": 12, "goal": "unit cost"}}
    assert client.post("/api/v1/challenges/generate", headers=student, json=changed).status_code == 502


def test_change_mission_rejects_two_unrelated_counts(client, student, sarvam):
    q = generate(client, student, concept="percentage-increase", context="school")["challenge"]
    evaluate(client, student, q["id"], answer="8", explanation="I divided the total by the item count")
    result = client.post("/api/v1/challenges/" + q["id"] + "/roadmap", headers=student)
    assert result.status_code == 502
    with SessionLocal() as db:
        assert "roadmap" not in db.get(GeneratedChallenge, q["id"]).params
