from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.report_service import (
    create_analytics_report,
    create_case_report,
    create_forecast_report,
)


router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"],
)


@router.get("/case/{crime_id}")
def download_case_report(
    crime_id: int,
    db: Session = Depends(get_db),
):
    try:
        path = create_case_report(
            db=db,
            crime_id=crime_id,
        )

        return FileResponse(
            path,
            media_type="application/pdf",
            filename=path.name,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error


@router.get("/analytics")
def download_analytics_report(
    db: Session = Depends(get_db),
):
    path = create_analytics_report(db)

    return FileResponse(
        path,
        media_type="application/pdf",
        filename=path.name,
    )


@router.get("/forecast")
def download_forecast_report():
    path = create_forecast_report()

    return FileResponse(
        path,
        media_type="application/pdf",
        filename=path.name,
    )