from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.risk_alert_service import (
    build_fir_risk_alert,
)


router = APIRouter(
    prefix="/api/risk-alerts",
    tags=["Preventive Intelligence and Risk Alerts"],
)


@router.get("/fir/{fir_number}")
def get_fir_risk_alert(
    fir_number: str,
    db: Session = Depends(get_db),
):
    result = build_fir_risk_alert(
        db=db,
        fir_number=fir_number,
    )

    indicators = result.get(
        "indicators",
        {},
    )

    total_indicators = sum(
        value
        for value in indicators.values()
        if isinstance(value, int)
        and not isinstance(value, bool)
    )

    investigation_pending = indicators.get(
        "investigation_pending",
        False,
    )

    if (
        total_indicators == 0
        and not investigation_pending
        and result["risk_score"] == 0
    ):
        raise HTTPException(
            status_code=404,
            detail=(
                "No linked risk intelligence records "
                "were found for this FIR."
            ),
        )

    return result