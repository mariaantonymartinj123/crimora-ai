from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.behavioral_profile_service import (
    build_behavioral_profile,
)


router = APIRouter(
    prefix="/api/behavioral-profile",
    tags=["Behavioral Profiling"],
)


@router.get("/{criminal_id}")
def get_behavioral_profile(
    criminal_id: str,
    db: Session = Depends(get_db),
):
    profile = build_behavioral_profile(
        db=db,
        criminal_id=criminal_id,
    )

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Criminal behavioral profile not found.",
        )

    return profile