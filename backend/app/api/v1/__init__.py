from fastapi import APIRouter

from app.api.v1 import coaching, documents, insights, learning, missions, profile, studio, voice

router = APIRouter(prefix="/api/v1")
router.include_router(coaching.router)
router.include_router(documents.router)
router.include_router(voice.router)
router.include_router(profile.router)
router.include_router(learning.router)
router.include_router(studio.router)
router.include_router(missions.router)
router.include_router(insights.router)
