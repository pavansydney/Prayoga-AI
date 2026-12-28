"""Optional teacher workstation for an oral teach-back. Default action only checks the workspace."""
import argparse
import asyncio
import re
import uuid

import httpx
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.config import BACKEND_DIR


class VoiceSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", env_prefix="SARVAM_VOICE_", extra="ignore")
    org_id: str = ""
    workspace_id: str = ""
    api_key: SecretStr = SecretStr("")
    app_id: str = ""


def deployment_count(settings, transport=None):
    org, workspace = settings.org_id, settings.workspace_id
    if not (settings.api_key.get_secret_value() and all(re.fullmatch(r"[\w-]+", v) for v in (org, workspace))):
        raise SystemExit("Missing Voice Agents org ID, workspace ID or dedicated key. No connection attempted.")
    endpoint = f"https://apps.sarvam.ai/api/app-authoring/v1/orgs/{org}/workspaces/{workspace}/deployments"
    with httpx.Client(timeout=10, transport=transport) as http:
        response = http.get(endpoint, params={"limit": 1}, headers={"X-API-Key": settings.api_key.get_secret_value()})
        response.raise_for_status()
        return int(response.json()["total"])


async def practice(settings, skill):
    from sarvam_conv_ai_sdk import AsyncDefaultAudioInterface, AsyncSamvaadAgent, InteractionConfig, InteractionType
    from sarvam_conv_ai_sdk.messages.types import UserIdentifierType

    config = InteractionConfig(
        user_identifier_type=UserIdentifierType.CUSTOM,
        user_identifier="practice-" + uuid.uuid4().hex,
        org_id=settings.org_id,
        workspace_id=settings.workspace_id,
        app_id=settings.app_id,
        interaction_type=InteractionType.CALL,
        agent_variables={"skill": skill},
        sample_rate=16000,
    )
    agent = AsyncSamvaadAgent(api_key=settings.api_key, config=config,
                             audio_interface=AsyncDefaultAudioInterface(input_sample_rate=16000))
    try:
        async with asyncio.timeout(90):
            await agent.start()
            await agent.wait_for_connect(timeout=8.0)
            await agent.wait_for_disconnect()
    finally:
        await agent.stop()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skill", help="Skill from the learner's PRAYOGA journey. Omit for a read-only check.")
    args = parser.parse_args()
    settings = VoiceSettings()
    count = deployment_count(settings)
    print(f"Deployments in this workspace: {count}")
    if args.skill is None:
        return
    if not count or not settings.app_id or not 1 <= len(args.skill.strip()) <= 64:
        raise SystemExit("Configure the Voice Agents app and choose a short skill.")
    if input("Send microphone audio to Sarvam for up to 90 seconds? This may incur charges. Type YES: ") == "YES":
        asyncio.run(practice(settings, args.skill.strip()))


if __name__ == "__main__":
    try:
        main()
    except ImportError:
        raise SystemExit("Install the optional sarvam-conv-ai-sdk[all] with PortAudio.") from None
    except Exception as error:
        raise SystemExit(f"Voice Agents operation stopped ({type(error).__name__}). Check workspace access.") from None
