from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from backend.services.crime_forecast_service import (
    forecast_district_crime,
    get_available_districts,
)


router = APIRouter(
    prefix="/api/forecast",
    tags=["Crime Forecasting"],
)


@router.get("/districts")
def available_districts(
    state: str | None = Query(
        default=None,
        description="Optional state filter",
    ),
):
    records = get_available_districts(
        state=state,
    )

    return {
        "total": len(records),
        "records": records,
    }


@router.get("/district")
def district_forecast(
    state: str = Query(...),
    district: str = Query(...),
    target_year: int = Query(
        ...,
        ge=2001,
        le=2100,
    ),
):
    try:
        return forecast_district_crime(
            state=state,
            district=district,
            target_year=target_year,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to generate crime forecast: "
                f"{error}"
            ),
        ) from error