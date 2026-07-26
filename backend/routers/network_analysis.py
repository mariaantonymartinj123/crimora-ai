from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.network_analysis_service import (
    build_fir_network,
)


router = APIRouter(
    prefix="/api/network",
    tags=["Criminal Network Analysis"],
)


@router.get("/fir/{fir_number}")
def network_by_fir(
    fir_number: str,
    db: Session = Depends(get_db),
):
    result = build_fir_network(
        db=db,
        fir_number=fir_number,
    )

    if result["summary"]["total_nodes"] <= 1:
        raise HTTPException(
            status_code=404,
            detail=(
                "No linked network records were found "
                "for this FIR."
            ),
        )

    return result