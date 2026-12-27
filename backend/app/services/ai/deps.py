"""FastAPI dependencies for AI services. Tests override these to fake the network."""

from fastapi import Depends

from app.core.config import Settings
from app.services.ai.client import SarvamClient
from app.services.ai.llm import SarvamLLMService
from app.services.ai.stt import SarvamSTTService


def get_ai_settings() -> Settings:
    # Re-read per request, so editing backend/.env needs no restart.
    return Settings()


def get_llm(settings: Settings = Depends(get_ai_settings)) -> SarvamLLMService:
    return SarvamLLMService(SarvamClient(settings))


def get_stt(settings: Settings = Depends(get_ai_settings)) -> SarvamSTTService:
    return SarvamSTTService(SarvamClient(settings))
