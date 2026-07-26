from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.cdr_service import (
    get_cdr_by_fir,
    get_cdr_by_id,
    get_cdr_summary,
    get_frequent_contact_links,
    get_top_suspicious_calls,
    search_cdr,
)


router = APIRouter(
    prefix="/api/cdr",
    tags=["Call Detail Record Intelligence"],
)


class CDRResponse(BaseModel):
    id: int
    call_id: str
    fir_number: str
    district: str
    crime_type: str
    call_time: datetime
    caller_name: str
    caller_number: str
    receiver_name: str
    receiver_number: str
    call_type: str
    duration_seconds: int
    network_provider: str
    tower_location: str
    imei_number: str
    is_frequent_contact: bool
    location_match: bool
    risk_level: str
    is_suspicious: bool
    remarks: str | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class CDRSearchResponse(BaseModel):
    total: int
    records: list[CDRResponse]


class CDRSummaryResponse(BaseModel):
    total_records: int
    linked_firs: int
    suspicious_calls: int
    frequent_contacts: int
    location_matches: int
    high_risk_calls: int
    critical_calls: int
    average_duration_seconds: float


@router.get(
    "/summary",
    response_model=CDRSummaryResponse,
)
def cdr_summary(
    db: Session = Depends(get_db),
):
    return get_cdr_summary(db)


@router.get(
    "/search",
    response_model=CDRSearchResponse,
)
def cdr_search(
    query: str | None = Query(
        default=None,
        description=(
            "Search by call ID, FIR number, name, "
            "phone number, or IMEI"
        ),
    ),
    district: str | None = Query(default=None),
    crime_type: str | None = Query(default=None),
    caller_name: str | None = Query(default=None),
    caller_number: str | None = Query(default=None),
    receiver_name: str | None = Query(default=None),
    receiver_number: str | None = Query(default=None),
    call_type: str | None = Query(default=None),
    network_provider: str | None = Query(default=None),
    tower_location: str | None = Query(default=None),
    imei_number: str | None = Query(default=None),
    risk_level: str | None = Query(default=None),
    is_frequent_contact: bool | None = Query(default=None),
    location_match: bool | None = Query(default=None),
    is_suspicious: bool | None = Query(default=None),
    minimum_duration: int | None = Query(
        default=None,
        ge=0,
    ),
    maximum_duration: int | None = Query(
        default=None,
        ge=0,
    ),
    limit: int = Query(
        default=50,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    if (
        minimum_duration is not None
        and maximum_duration is not None
        and minimum_duration > maximum_duration
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "minimum_duration cannot be greater "
                "than maximum_duration."
            ),
        )

    total, records = search_cdr(
        db=db,
        query=query,
        district=district,
        crime_type=crime_type,
        caller_name=caller_name,
        caller_number=caller_number,
        receiver_name=receiver_name,
        receiver_number=receiver_number,
        call_type=call_type,
        network_provider=network_provider,
        tower_location=tower_location,
        imei_number=imei_number,
        risk_level=risk_level,
        is_frequent_contact=is_frequent_contact,
        location_match=location_match,
        is_suspicious=is_suspicious,
        minimum_duration=minimum_duration,
        maximum_duration=maximum_duration,
        limit=limit,
    )

    return {
        "total": total,
        "records": records,
    }


@router.get(
    "/suspicious",
    response_model=CDRSearchResponse,
)
def suspicious_calls(
    limit: int = Query(
        default=20,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    records = get_top_suspicious_calls(
        db=db,
        limit=limit,
    )

    return {
        "total": len(records),
        "records": records,
    }


@router.get("/frequent-links")
def frequent_contact_links(
    limit: int = Query(
        default=50,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    records = get_frequent_contact_links(
        db=db,
        limit=limit,
    )

    return {
        "total": len(records),
        "records": records,
    }


@router.get(
    "/fir/{fir_number}",
    response_model=CDRSearchResponse,
)
def cdr_by_fir(
    fir_number: str,
    limit: int = Query(
        default=200,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    records = get_cdr_by_fir(
        db=db,
        fir_number=fir_number,
        limit=limit,
    )

    return {
        "total": len(records),
        "records": records,
    }


@router.get(
    "/{call_id}",
    response_model=CDRResponse,
)
def cdr_profile(
    call_id: str,
    db: Session = Depends(get_db),
):
    record = get_cdr_by_id(
        db=db,
        call_id=call_id,
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="CDR record not found.",
        )

    return record