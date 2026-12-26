import hashlib
import secrets

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import StudentProfile, User


def new_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def current_profile(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> StudentProfile:
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() == "bearer" and token:
        profile = db.scalar(
            select(StudentProfile).join(User).where(User.token_hash == hash_token(token))
        )
        if profile:
            return profile
    raise HTTPException(status.HTTP_401_UNAUTHORIZED, "A valid session token is required.")
