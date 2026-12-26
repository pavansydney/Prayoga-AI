from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_profile
from app.models import StudentProfile
from app.schemas import ChallengeOut, GrowthOut, MasteryOut
from app.services import insights, learning

router = APIRouter(tags=["insights"])


@router.get("/growth", response_model=GrowthOut)
def growth(profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db)):
    """Experimental learning indicators computed from this student's recorded activity."""
    return insights.student_growth(db, profile)


@router.get("/growth/sample", response_model=GrowthOut)
def growth_sample(profile: StudentProfile = Depends(current_profile)):
    """Fictional data for previewing the dashboard. Never mixed with real activity."""
    return insights.sample_growth(profile.language)


@router.get("/mastery", response_model=list[MasteryOut])
def mastery(profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db)):
    by_concept = insights.masteries(learning.round_records(db, profile.id))
    return [insights.mastery_view(m, profile.language) for m in by_concept.values()]


@router.get("/recommendations", response_model=list[ChallengeOut])
def recommendations(
    limit: int = Query(default=5, ge=1, le=10),
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
):
    rounds = learning.round_records(db, profile.id)
    return insights.recommended_views(db, profile, rounds, limit)
