from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.investigation_service import (
    get_complete_investigation,
)


router = APIRouter(
    prefix="/api/investigation",
    tags=["Unified FIR Investigation"],
)


@router.get("/fir/{fir_number}")
def complete_fir_investigation(
    fir_number: str,
    db: Session = Depends(get_db),
):
    result = get_complete_investigation(
        db=db,
        fir_number=fir_number,
    )

    if result["records_found"] == 0:
        raise HTTPException(
            status_code=404,
            detail=(
                "No linked investigation records "
                "were found for this FIR."
            ),
        )

    return result