import httpx
import pytest
from pydantic import SecretStr

from voice_practice import VoiceSettings, deployment_count


def test_voice_workspace_check_uses_dedicated_key_and_never_opens_mic():
    def handler(request):
        assert request.method == "GET"
        assert request.url.host == "apps.sarvam.ai"
        assert request.url.path.endswith("/orgs/org/workspaces/workspace/deployments")
        assert request.headers["X-API-Key"] == "fixture"
        return httpx.Response(200, json={"total": 3})
    settings = VoiceSettings(org_id="org", workspace_id="workspace", api_key=SecretStr("fixture"))
    assert deployment_count(settings, httpx.MockTransport(handler)) == 3
    settings.api_key = SecretStr("")
    with pytest.raises(SystemExit):
        deployment_count(settings, httpx.MockTransport(handler))
