from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.content.catalog import MISSION_BY_ID
from app.content.missions import MISSIONS
from app.core.database import get_db
from app.core.security import current_profile
from app.engines.missions import parse_values, verify
from app.models import MissionSubmission, StudentProfile
from app.schemas import MissionOut, MissionResult, MissionSubmitInput
from app.services import insights, presenter

router = APIRouter(tags=["missions"])


@router.get("/missions", response_model=list[MissionOut])
def list_missions(profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db)):
    statuses = insights.mission_statuses(db, profile.id)
    return [presenter.mission_view(m, profile.language, statuses.get(m.id, "new")) for m in MISSIONS]


@router.post("/missions/{mission_id}/submit", response_model=MissionResult)
def submit_mission(
    mission_id: str,
    payload: MissionSubmitInput,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
):
    mission = MISSION_BY_ID.get(mission_id)
    if mission is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Mission not found.")
    values = parse_values(mission, payload.values)
    result_status, detail = verify(mission, values)
    db.add(
        MissionSubmission(
            profile_id=profile.id, mission_id=mission_id, values=values, status=result_status
        )
    )
    db.commit()
    return MissionResult(status=result_status, detail=detail.get(profile.language))
