from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.schemas.victim import (
    VictimResponse,
    VictimSearchResponse,
    VictimSummaryResponse,
)
from backend.services.victim_service import (
    get_repeat_victim_names,
    get_victim_by_id,
    get_victims_by_fir,
    get_victim_summary,
    search_victims,
)


router = APIRouter(
    prefix="/api/victims",
    tags=["Victim Intelligence"],
)


@router.get(
    "/summary",
    response_model=VictimSummaryResponse,
)
def victim_summary(
    db: Session = Depends(get_db),
):
    return get_victim_summary(db)


@router.get(
    "/search",
    response_model=VictimSearchResponse,
)
def victim_search(
    query: str | None = Query(
        default=None,
        description=(
            "Search by victim name, victim ID, or FIR number"
        ),
    ),
    district: str | None = Query(
        default=None,
    ),
    crime_type: str | None = Query(
        default=None,
    ),
    gender: str | None = Query(
        default=None,
    ),
    minimum_age: int | None = Query(
        default=None,
        ge=0,
        le=110,
    ),
    maximum_age: int | None = Query(
        default=None,
        ge=0,
        le=110,
    ),
    injury_level: str | None = Query(
        default=None,
    ),
    victim_status: str | None = Query(
        default=None,
    ),
    vulnerability_type: str | None = Query(
        default=None,
    ),
    identity_protected: bool | None = Query(
        default=None,
    ),
    limit: int = Query(
        default=50,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    if (
        minimum_age is not None
        and maximum_age is not None
        and minimum_age > maximum_age
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "minimum_age cannot be greater "
                "than maximum_age."
            ),
        )

    total, records = search_victims(
        db=db,
        query=query,
        district=district,
        crime_type=crime_type,
        gender=gender,
        minimum_age=minimum_age,
        maximum_age=maximum_age,
        injury_level=injury_level,
        victim_status=victim_status,
        vulnerability_type=vulnerability_type,
        identity_protected=identity_protected,
        limit=limit,
    )

    return {
        "total": total,
        "records": records,
    }


@router.get(
    "/repeat-victims",
)
def repeat_victims(
    limit: int = Query(
        default=50,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    records = get_repeat_victim_names(
        db=db,
        limit=limit,
    )

    return {
        "total": len(records),
        "records": records,
    }


@router.get(
    "/fir/{fir_number}",
    response_model=VictimSearchResponse,
)
def victims_by_fir(
    fir_number: str,
    db: Session = Depends(get_db),
):
    records = get_victims_by_fir(
        db=db,
        fir_number=fir_number,
    )

    return {
        "total": len(records),
        "records": records,
    }


@router.get(
    "/{victim_id}",
    response_model=VictimResponse,
)
def victim_profile(
    victim_id: str,
    db: Session = Depends(get_db),
):
    victim = get_victim_by_id(
        db=db,
        victim_id=victim_id,
    )

    if victim is None:
        raise HTTPException(
            status_code=404,
            detail="Victim record not found.",
        )

    return victim