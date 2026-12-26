from datetime import timedelta

from app.content.catalog import CHALLENGE_BY_ID
from app.content.challenges import CHALLENGES
from app.core.database import SessionLocal
from app.models import ChallengeRound
from app.services.presenter import option_views

API = "/api/v1"


def attempt(client, headers, challenge_id, answer, **extra):
    url = f"{API}/challenges/{challenge_id}/attempt"
    response = client.post(url, json={"answer": answer, **extra}, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def reason(client, headers, challenge_id, option="a"):
    return client.post(f"{API}/challenges/{challenge_id}/reasoning", json={"option_id": option}, headers=headers)


def growth(client, headers):
    return client.get(f"{API}/growth", headers=headers).json()


def test_requests_without_a_valid_token_are_rejected(client):
    for path in ("/profile", "/feed", "/growth", "/missions"):
        assert client.get(f"{API}{path}").status_code == 401
        assert client.get(f"{API}{path}", headers={"Authorization": "Bearer nope"}).status_code == 401


def test_students_only_see_their_own_data(client, student):
    attempt(client, student, "unit-rates-f", "80")
    client.put(f"{API}/discoveries/unit-rates-f/save", headers=student)
    other = {"Authorization": f"Bearer {client.post(f'{API}/onboarding', json={'demo': True}).json()['token']}"}
    assert growth(client, other)["overall"]["evidence_count"] == 0
    assert client.get(f"{API}/discoveries/saved", headers=other).json() == []


def test_answer_keys_are_never_sent(client, student):
    body = client.get(f"{API}/challenges/unit-rates-f", headers=student).text
    for secret in ("correct_option", "calculation", "misconceptions", '"explanation"'):
        assert secret not in body


def test_wrong_answer_gives_hint_without_revealing(client, student):
    result = attempt(client, student, "unit-rates-f", "90")
    assert result["correct"] is False
    assert result["feedback"] and result["hints"] and result["explanation"] is None


def test_explanation_waits_for_reasoning_check(client, student):
    result = attempt(client, student, "unit-rates-f", "80")
    assert result["correct"] and result["reasoning"] and result["explanation"] is None
    assert result["next_challenge_id"] == "unit-rates-u"
    answered = reason(client, student, "unit-rates-f").json()
    assert answered["correct"] and answered["explanation"]
    assert reason(client, student, "unit-rates-f").status_code == 409


def test_supermarket_journey_updates_transfer_score(client, student):
    attempt(client, student, "unit-rates-f", "90")  # first try wrong, then solved with a hint
    attempt(client, student, "unit-rates-f", "80")
    reason(client, student, "unit-rates-f")
    attempt(client, student, "unit-rates-u", "7")
    reason(client, student, "unit-rates-u")
    assert growth(client, student)["overall"]["transfer_score"] is None

    attempt(client, student, "unit-rates-a", "25")
    concept = growth(client, student)["concepts"][0]
    assert concept["academic_accuracy"] == 100
    assert concept["practical_accuracy"] == 50
    assert concept["transfer_score"] == 75  # 0.5*50 + 0.3*100 + 0.2*100
    assert concept["misconceptions"][0]["code"] == "picked-costlier-unit"
    assert "bottle A" in concept["misconceptions"][0]["feedback"]  # from the question that was missed


def test_revealed_answers_and_quick_retries_do_not_count(client, student):
    client.post(f"{API}/challenges/percentages-f/reveal", headers=student)
    result = attempt(client, student, "percentages-f", "720")
    assert result["correct"] and result["reasoning"] is None
    assert growth(client, student)["overall"]["evidence_count"] == 0

    attempt(client, student, "percentages-u", "50")
    attempt(client, student, "percentages-u", "150")
    attempt(client, student, "percentages-u", "150")
    overall = growth(client, student)["overall"]
    assert overall["evidence_count"] == 1 and overall["practical_accuracy"] == 0


def test_spaced_revision_starts_a_new_round(client, student):
    attempt(client, student, "speed-time-a", "3")
    attempt(client, student, "speed-time-a", "50")
    profile_id = client.get(f"{API}/profile", headers=student).json()["id"]
    with SessionLocal() as db:
        row = db.query(ChallengeRound).filter_by(profile_id=profile_id).one()
        row.solved_at -= timedelta(hours=13)
        row.created_at -= timedelta(hours=13)
        db.commit()
    attempt(client, student, "speed-time-a", "50")
    assert growth(client, student)["overall"]["academic_accuracy"] == 100


def test_invalid_input_returns_clear_errors(client, student):
    post = lambda path, body: client.post(f"{API}{path}", json=body, headers=student)  # noqa: E731
    assert post("/challenges/unit-rates-f/attempt", {"answer": "lots"}).status_code == 422
    assert post("/challenges/nope/attempt", {"answer": "1"}).status_code == 404
    assert post("/missions/plate-pi/submit", {"values": {"diameter": "0"}}).status_code == 422
    assert client.post(f"{API}/onboarding", json={"profile": {"nickname": "a@b.com", "grade": 7,
                       "interests": ["art"]}}).status_code == 422


def test_language_switch_localizes_content(client, student):
    profile = client.get(f"{API}/profile", headers=student).json()
    profile["language"] = "te-IN"
    assert client.put(f"{API}/profile", json=profile, headers=student).status_code == 200
    title = client.get(f"{API}/challenges/unit-rates-f", headers=student).json()["title"]
    assert "షాంపూ" in title


def test_feed_batches_do_not_repeat(client, student):
    first = client.get(f"{API}/feed", headers=student).json()["items"]
    seen = ",".join(c["id"] for c in first)
    second = client.get(f"{API}/feed", params={"exclude": seen}, headers=student).json()["items"]
    assert len(first) == len(second) == 5
    assert not {c["id"] for c in first} & {c["id"] for c in second}


def test_correct_option_position_gives_nothing_away():
    firsts = [
        option_views(f"{c.id}:why", c.reasoning.options, "en-IN")[0].id == c.reasoning.correct
        for c in CHALLENGES
        if c.reasoning
    ]
    assert 0.1 < sum(firsts) / len(firsts) < 0.6


def test_feed_can_exclude_the_whole_library(client, student):
    everything = ",".join(c.id for c in CHALLENGES)
    response = client.get(f"{API}/feed", params={"exclude": everything}, headers=student)
    assert response.status_code == 200 and response.json()["items"] == []


def test_scan_objects_respect_grade(client, student):
    profile = client.get(f"{API}/profile", headers=student).json() | {"grade": 6}
    client.put(f"{API}/profile", json=profile, headers=student)
    bicycle = client.get(f"{API}/discover/objects/bicycle", headers=student).json()
    assert CHALLENGE_BY_ID[bicycle["challenge_id"]].min_grade <= 6


def test_missions_are_verified_deterministically(client, student):
    url = f"{API}/missions/notebook-diagonal/submit"
    good = client.post(url, json={"values": {"width": "18", "height": "24", "diagonal": "30"}}, headers=student)
    assert good.json()["status"] == "verified"
    bad = client.post(url, json={"values": {"width": "18", "height": "24", "diagonal": "42"}}, headers=student)
    assert bad.json()["status"] == "needs_review"
    assert growth(client, student)["missions_completed"] == 1
    missions = client.get(f"{API}/missions", headers=student).json()
    assert next(m for m in missions if m["id"] == "notebook-diagonal")["status"] == "verified"


def test_sample_growth_is_labelled_and_separate(client, student):
    sample = client.get(f"{API}/growth/sample", headers=student).json()
    assert sample["sample"] and sample["overall"]["transfer_score"] is not None
    assert growth(client, student)["sample"] is False
    assert growth(client, student)["overall"]["evidence_count"] == 0


def test_text_discovery_matches_objects_in_any_language(client, student):
    for description in ("a ceiling fan", "సీలింగ్ ఫ్యాన్", "छत का पंखा"):
        result = client.post(f"{API}/discover/text", json={"description": description}, headers=student)
        assert [o["id"] for o in result.json()] == ["ceiling-fan"]


def test_delete_profile_removes_access(client, student):
    attempt(client, student, "unit-rates-a", "25")
    assert client.delete(f"{API}/profile", headers=student).status_code == 204
    assert client.get(f"{API}/profile", headers=student).status_code == 401
