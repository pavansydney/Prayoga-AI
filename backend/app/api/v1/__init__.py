from fastapi import APIRouter

from app.api.v1 import insights, learning, missions, profile, voice

router = APIRouter(prefix="/api/v1")
router.include_router(voice.router)
router.include_router(profile.router)
router.include_router(learning.router)
router.include_router(missions.router)
router.include_router(insights.router)
