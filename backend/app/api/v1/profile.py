from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_profile, hash_token, new_token
from app.models import StudentProfile, User
from app.schemas import OnboardingInput, ProfileInput, ProfileOut, SessionOut

router = APIRouter(tags=["profile"])

def _out(profile: StudentProfile) -> ProfileOut:
    return ProfileOut(
        id=profile.id,
        nickname=profile.nickname,
        language=profile.language,
        grade=profile.grade,
        interests=profile.interests,
        goals=profile.goals,
    )


@router.post("/onboarding", response_model=SessionOut, status_code=status.HTTP_201_CREATED)
def onboarding(payload: OnboardingInput, db: Session = Depends(get_db)):
    data = payload.profile
    token = new_token()
    user = User(token_hash=hash_token(token))
    user.profile = StudentProfile(**data.model_dump())
    db.add(user)
    db.commit()
    return SessionOut(token=token, profile=_out(user.profile))


@router.get("/profile", response_model=ProfileOut)
def get_profile(profile: StudentProfile = Depends(current_profile)):
    return _out(profile)


@router.put("/profile", response_model=ProfileOut)
def update_profile(
    payload: ProfileInput,
    profile: StudentProfile = Depends(current_profile),
    db: Session = Depends(get_db),
):
    for key, value in payload.model_dump().items():
        setattr(profile, key, value)
    db.commit()
    return _out(profile)


@router.delete("/profile", status_code=status.HTTP_204_NO_CONTENT)
def delete_profile(profile: StudentProfile = Depends(current_profile), db: Session = Depends(get_db)):
    """Delete the session user and all of their learning data."""
    db.delete(profile.user)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
