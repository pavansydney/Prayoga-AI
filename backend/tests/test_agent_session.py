import httpx
import pytest

PATH = "/api/v1/voice/session"


@pytest.fixture
def configured(monkeypatch):
    for name in ("ORG_ID", "WORKSPACE_ID", "APP_ID", "API_KEY"):
        monkeypatch.setenv("SARVAM_VOICE_" + name, "fixture")
    monkeypatch.setenv("AI_DAILY_VOICE_SESSION_LIMIT", "1")


def test_session(client, student, configured, monkeypatch):
    calls = []
    data = {"url": "wss://apps.sarvam.ai/socket", "reference_id": "test"}

    async def get(self, url, params, headers):
        assert url.endswith("/orgs/fixture/workspaces/fixture/apps/fixture/url")
        assert params == {"interaction_type": "call"}
        assert headers["X-API-Key"] == "fixture"
        calls.append(url)
        return httpx.Response(200, json=dict(data, extra="private"), request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx.AsyncClient, "get", get)
    assert client.post(PATH).status_code == 401
    result = client.post(PATH, headers=student, json={"app_id": "other"})
    assert result.status_code == 200
    assert "no-store" in result.headers["cache-control"]
    assert result.json() == data
    assert client.post(PATH, headers=student).status_code == 429
    assert len(calls) == 1


@pytest.mark.parametrize("case", ["host", "missing", "timeout", "limited", "invalid", "off"])
def test_unavailable(client, student, configured, monkeypatch, case):
    async def get(self, url, **kwargs):
        if case == "timeout":
            raise httpx.ReadTimeout("private")
        data = {"url": "wss://example.org/private", "reference_id": "private"}
        return httpx.Response(429 if case == "limited" else 200,
                              json={} if case == "missing" else data, request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx.AsyncClient, "get", get)
    if case == "invalid":
        monkeypatch.setenv("SARVAM_VOICE_APP_ID", "../bad")
    if case == "off":
        monkeypatch.setenv("SARVAM_VOICE_API_KEY", "")
    result = client.post(PATH, headers=student)
    assert result.status_code == {"limited": 429, "off": 503, "invalid": 503}.get(case, 502)
    assert "private" not in result.text
