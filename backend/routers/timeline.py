from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.investigation_timeline import InvestigationTimeline
from backend.services.timeline_service import (
    get_pending_cases,
    get_timeline_by_fir,
    get_timeline_event_by_id,
    get_timeline_summary,
    search_timeline_events,
)


router = APIRouter(
    prefix="/api/timeline",
    tags=["Investigation Timeline"],
)


class TimelineResponse(BaseModel):
    id: int
    timeline_id: str
    fir_number: str
    district: str
    crime_type: str
    event_date: date
    event_name: str
    event_status: str
    assigned_officer: str | None = None
    remarks: str | None = None
    sequence_number: int

    model_config = ConfigDict(
        from_attributes=True
    )


class TimelineSearchResponse(BaseModel):
    total: int
    records: list[TimelineResponse]


class TimelineSummaryResponse(BaseModel):
    total_events: int
    total_firs: int
    completed_events: int
    pending_events: int
    in_progress_events: int
    chargesheets_filed: int
    arrests_made: int


@router.get(
    "/summary",
    response_model=TimelineSummaryResponse,
)
def timeline_summary(
    db: Session = Depends(get_db),
):
    return get_timeline_summary(db)


@router.get(
    "/search",
    response_model=TimelineSearchResponse,
)
def timeline_search(
    district: str | None = Query(default=None),
    crime_type: str | None = Query(default=None),
    event_name: str | None = Query(default=None),
    event_status: str | None = Query(default=None),
    assigned_officer: str | None = Query(default=None),
    limit: int = Query(
        default=100,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    total, records = search_timeline_events(
        db=db,
        district=district,
        crime_type=crime_type,
        event_name=event_name,
        event_status=event_status,
        assigned_officer=assigned_officer,
        limit=limit,
    )

    return {
        "total": total,
        "records": records,
    }


@router.get("/pending-cases")
def pending_cases(
    days: int = Query(
        default=90,
        ge=1,
        le=3650,
    ),
    limit: int = Query(
        default=100,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    records = get_pending_cases(
        db=db,
        days=days,
        limit=limit,
    )

    return {
        "total": len(records),
        "days_threshold": days,
        "records": records,
    }


@router.get(
    "/fir/{fir_number}",
    response_model=TimelineSearchResponse,
)
def timeline_by_fir(
    fir_number: str,
    db: Session = Depends(get_db),
):
    records = get_timeline_by_fir(
        db=db,
        fir_number=fir_number,
    )

    return {
        "total": len(records),
        "records": records,
    }


@router.get(
    "/event/{timeline_id}",
    response_model=TimelineResponse,
)
def timeline_event(
    timeline_id: str,
    db: Session = Depends(get_db),
):
    event = get_timeline_event_by_id(
        db=db,
        timeline_id=timeline_id,
    )

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Timeline event not found.",
        )

    return event