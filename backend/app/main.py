from contextlib import asynccontextmanager

from alembic import command
from alembic.config import Config
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import router
from app.content.challenges import CHALLENGES
from app.core.config import BACKEND_DIR, Settings, get_settings
from app.core.errors import AIError
from app.engines.evaluation import InvalidAnswer
from app.schemas import HealthOut
from app.services.learning import LearningStateError

VERSION = "0.2.0"


def run_migrations(url: str) -> None:
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    command.upgrade(config, "head")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    run_migrations(get_settings().sqlalchemy_url)
    yield


app = FastAPI(
    title="PRAYOGA API",
    version=VERSION,
    description="Experiential learning API: server-computed answers, Sarvam AI for language and speech.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origin_list,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)
app.include_router(router)


@app.exception_handler(InvalidAnswer)
def invalid_answer(_request: Request, error: InvalidAnswer):
    return JSONResponse({"detail": str(error)}, status.HTTP_422_UNPROCESSABLE_CONTENT)


@app.exception_handler(LearningStateError)
def learning_state(_request: Request, error: LearningStateError):
    return JSONResponse({"detail": str(error)}, status.HTTP_409_CONFLICT)


@app.exception_handler(AIError)
def ai_error(_request: Request, error: AIError):
    headers = {"Retry-After": str(error.retry_after)} if error.retry_after else None
    return JSONResponse(
        {"detail": error.message, "code": error.code, "sarvam_request_id": error.request_id},
        error.status_code,
        headers,
    )


@app.get("/api/v1/health", response_model=HealthOut, tags=["health"])
def health():
    # Reports only whether a key is present; it does not call Sarvam or prove the key works.
    has_key = bool(Settings().sarvam_api_key.get_secret_value().strip())
    return HealthOut(
        status="ok",
        version=VERSION,
        content_mode="curated-and-generated",
        sarvam="key_present" if has_key else "key_missing",
        challenges=len(CHALLENGES),
    )
