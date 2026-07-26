from fastapi import APIRouter, HTTPException, Query

from backend.services.forecast_service import (
    build_forecast_summary,
    get_available_filters,
)


router = APIRouter(
    prefix="/api/forecast",
    tags=["Crime Forecasting"],
)


@router.get("/summary")
def forecast_summary(
    state: str | None = Query(default=None),
    crime_type: str | None = Query(default=None),
    limit: int = Query(
        default=15,
        ge=5,
        le=50,
    ),
):
    try:
        return build_forecast_summary(
            state=state,
            crime_type=crime_type,
            limit=limit,
        )

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


@router.get("/filters")
def forecast_filters():
    try:
        return get_available_filters()

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error