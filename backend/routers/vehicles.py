from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.vehicle_service import (
    get_vehicle_by_id,
    get_vehicle_by_registration,
    get_vehicles_by_fir,
    get_vehicle_summary,
    search_vehicles,
)


router = APIRouter(
    prefix="/api/vehicles",
    tags=["Vehicle Intelligence"],
)


class VehicleResponse(BaseModel):
    id: int
    vehicle_id: str
    fir_number: str
    district: str
    crime_type: str
    registration_number: str
    vehicle_type: str
    manufacturer: str
    model: str
    color: str
    manufacturing_year: int
    owner_name: str
    chassis_number: str
    engine_number: str
    involvement_type: str
    vehicle_status: str
    insurance_valid: bool
    gps_available: bool
    vehicle_image_path: str | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class VehicleSearchResponse(BaseModel):
    total: int
    records: list[VehicleResponse]


class VehicleSummaryResponse(BaseModel):
    total_vehicles: int
    linked_firs: int
    seized_vehicles: int
    stolen_vehicles: int
    recovered_vehicles: int
    suspected_vehicles: int
    gps_enabled: int
    insurance_expired: int


@router.get(
    "/summary",
    response_model=VehicleSummaryResponse,
)
def vehicle_summary(
    db: Session = Depends(get_db),
):
    return get_vehicle_summary(db)


@router.get(
    "/search",
    response_model=VehicleSearchResponse,
)
def vehicle_search(
    query: str | None = Query(
        default=None,
        description=(
            "Search by vehicle ID, registration number, "
            "FIR number, or owner name"
        ),
    ),
    district: str | None = Query(default=None),
    crime_type: str | None = Query(default=None),
    vehicle_type: str | None = Query(default=None),
    manufacturer: str | None = Query(default=None),
    color: str | None = Query(default=None),
    owner_name: str | None = Query(default=None),
    involvement_type: str | None = Query(default=None),
    vehicle_status: str | None = Query(default=None),
    insurance_valid: bool | None = Query(default=None),
    gps_available: bool | None = Query(default=None),
    minimum_year: int | None = Query(
        default=None,
        ge=1900,
        le=2100,
    ),
    maximum_year: int | None = Query(
        default=None,
        ge=1900,
        le=2100,
    ),
    limit: int = Query(
        default=50,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    if (
        minimum_year is not None
        and maximum_year is not None
        and minimum_year > maximum_year
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "minimum_year cannot be greater "
                "than maximum_year."
            ),
        )

    total, records = search_vehicles(
        db=db,
        query=query,
        district=district,
        crime_type=crime_type,
        vehicle_type=vehicle_type,
        manufacturer=manufacturer,
        color=color,
        owner_name=owner_name,
        involvement_type=involvement_type,
        vehicle_status=vehicle_status,
        insurance_valid=insurance_valid,
        gps_available=gps_available,
        minimum_year=minimum_year,
        maximum_year=maximum_year,
        limit=limit,
    )

    return {
        "total": total,
        "records": records,
    }


@router.get(
    "/fir/{fir_number}",
    response_model=VehicleSearchResponse,
)
def vehicles_by_fir(
    fir_number: str,
    db: Session = Depends(get_db),
):
    records = get_vehicles_by_fir(
        db=db,
        fir_number=fir_number,
    )

    return {
        "total": len(records),
        "records": records,
    }


@router.get(
    "/registration/{registration_number}",
    response_model=VehicleResponse,
)
def vehicle_by_registration(
    registration_number: str,
    db: Session = Depends(get_db),
):
    vehicle = get_vehicle_by_registration(
        db=db,
        registration_number=registration_number,
    )

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle record not found.",
        )

    return vehicle


@router.get(
    "/{vehicle_id}",
    response_model=VehicleResponse,
)
def vehicle_profile(
    vehicle_id: str,
    db: Session = Depends(get_db),
):
    vehicle = get_vehicle_by_id(
        db=db,
        vehicle_id=vehicle_id,
    )

    if vehicle is None:
        raise HTTPException(
            status_code=404,
            detail="Vehicle record not found.",
        )

    return vehicle