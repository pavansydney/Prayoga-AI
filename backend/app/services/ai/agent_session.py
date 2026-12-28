"""Only issue call sessions for the configured agent. Never forward arbitrary URLs or headers."""
import re
from urllib.parse import urlsplit

import httpx

from app.core.errors import AIError
from app.services.usage import AIAction


async def sign_session(action: AIAction):
    s = action.settings
    ids = (s.sarvam_voice_org_id, s.sarvam_voice_workspace_id, s.sarvam_voice_app_id)
    if not s.voice_agent_ready or not all(re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", v) for v in ids):
        raise AIError("disabled", "Voice tutor unavailable.", 503)
    org, workspace, app = ids
    endpoint = f"https://apps.sarvam.ai/api/app-runtime/orgs/{org}/workspaces/{workspace}/apps/{app}/url"
    with action.call("voice_session", "talk", "voice-agents"):
        try:
            async with httpx.AsyncClient(timeout=9) as client:
                result = await client.get(
                    endpoint, params={"interaction_type": "call"},
                    headers={"X-API-Key": s.sarvam_voice_api_key.get_secret_value().strip()},
                )
                if result.status_code == 429:
                    raise AIError("rate_limited", "Try again later.", 429)
                result.raise_for_status()
                data = result.json()
                url, ref = data["url"], data["reference_id"]
                parsed = urlsplit(url)
                if (parsed.scheme != "wss" or parsed.netloc != "apps.sarvam.ai"
                        or not isinstance(ref, str) or not ref):
                    raise ValueError
                return {"url": url, "reference_id": ref}
        except (httpx.HTTPError, TypeError, ValueError, KeyError, AttributeError):
            raise AIError("upstream_error", "Could not start the voice tutor.") from None
