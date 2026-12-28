from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    database_url: str = ""
    cors_origins: str = "http://localhost:3000"
    sarvam_api_key: SecretStr = SecretStr("")

    sarvam_llm_model: str = "sarvam-105b"
    sarvam_stt_model: str = "saaras:v4"
    sarvam_tts_model: str = "bulbul:v4-flash"
    # "none" sends a null reasoning_effort (reasoning off): much faster and cheaper for short tasks.
    sarvam_llm_reasoning_effort: Literal["none", "low", "medium", "high"] = "none"

    sarvam_voice_api_key: SecretStr = SecretStr("")
    sarvam_voice_org_id: str = ""
    sarvam_voice_workspace_id: str = ""
    sarvam_voice_app_id: str = ""
    ai_daily_voice_session_limit: int = 12

    @property
    def voice_agent_ready(self) -> bool:
        return bool(self.voice_input_enabled and self.ai_daily_voice_session_limit > 0
                    and self.sarvam_voice_api_key.get_secret_value().strip()
                    and self.sarvam_voice_org_id and self.sarvam_voice_workspace_id and self.sarvam_voice_app_id)

    sarvam_planner_id: str = ""
    ai_generation_enabled: bool = True
    voice_input_enabled: bool = True
    document_ai_enabled: bool = True
    ai_daily_document_read_limit: int = 45
    ai_translation_enabled: bool = True
    ai_daily_translation_limit: int = 20

    ai_request_timeout_seconds: float = 30
    ai_max_retries: int = 1
    ai_cache_enabled: bool = True
    # Per session: learner actions that call AI. Application-wide: individual Sarvam calls.
    ai_max_requests_per_minute: int = 10
    ai_app_requests_per_minute: int = 40
    ai_daily_request_limit: int = 100
    ai_daily_llm_limit: int = 60
    ai_daily_tts_limit: int = 60
    ai_daily_stt_limit: int = 40
    ai_daily_document_limit: int = 5
    ai_max_audio_duration_seconds: float = 20
    ai_max_file_size_mb: float = 5

    @property
    def sqlalchemy_url(self) -> str:
        if self.database_url:
            return self.database_url
        return f"sqlite:///{(BACKEND_DIR / 'prayoga.db').as_posix()}"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
