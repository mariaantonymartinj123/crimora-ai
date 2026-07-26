from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas.criminal_history import (
    CriminalHistoryResponse,
)
from backend.services.criminal_history_service import (
    get_criminal_history_summary,
    get_offender_profile,
    get_repeat_offenders,
    search_criminal_history,
)


router = APIRouter(
    prefix="/api/criminal-history",
    tags=["Criminal History"],
)


@router.get(
    "/search",
    response_model=list[
        CriminalHistoryResponse
    ],
)
def search_history(
    query: str | None = None,
    criminal_id: str | None = None,
    fir_number: str | None = None,
    district: str | None = None,
    risk_level: str | None = None,
    arrest_status: str | None = None,
    repeat_only: bool = False,
    limit: int = Query(
        default=100,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    return search_criminal_history(
        db=db,
        query=query,
        criminal_id=criminal_id,
        fir_number=fir_number,
        district=district,
        risk_level=risk_level,
        arrest_status=arrest_status,
        repeat_only=repeat_only,
        limit=limit,
    )


@router.get("/summary")
def history_summary(
    db: Session = Depends(get_db),
):
    return get_criminal_history_summary(
        db
    )


@router.get("/repeat-offenders")
def repeat_offenders(
    minimum_cases: int = Query(
        default=2,
        ge=2,
    ),
    limit: int = Query(
        default=100,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    return get_repeat_offenders(
        db=db,
        minimum_cases=minimum_cases,
        limit=limit,
    )


@router.get("/offender/{criminal_id}")
def offender_profile(
    criminal_id: str,
    db: Session = Depends(get_db),
):
    result = get_offender_profile(
        db=db,
        criminal_id=criminal_id,
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Offender not found.",
        )

    return result