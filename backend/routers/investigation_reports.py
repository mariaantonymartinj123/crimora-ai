from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.investigation_report_service import (
    generate_investigation_pdf,
)


router = APIRouter(
    prefix="/api/reports",
    tags=["Investigation Reports"],
)


@router.get("/investigation/{fir_number}")
def download_investigation_report(
    fir_number: str,
    db: Session = Depends(get_db),
):
    try:
        report_path = generate_investigation_pdf(
            db=db,
            fir_number=fir_number,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to generate investigation report: "
                f"{error}"
            ),
        ) from error

    report_file = Path(report_path)

    if not report_file.exists():
        raise HTTPException(
            status_code=500,
            detail="The report file was not created.",
        )

    return FileResponse(
        path=str(report_file),
        media_type="application/pdf",
        filename=report_file.name,
    )