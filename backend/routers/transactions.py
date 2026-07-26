from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.services.transaction_service import (
    get_top_suspicious_transactions,
    get_transaction_by_id,
    get_transactions_by_fir,
    get_transaction_summary,
    search_transactions,
)


router = APIRouter(
    prefix="/api/transactions",
    tags=["Financial Transaction Intelligence"],
)


class TransactionResponse(BaseModel):
    id: int
    transaction_id: str
    fir_number: str
    district: str
    crime_type: str
    transaction_time: datetime
    transaction_type: str
    amount: float
    currency: str
    sender_name: str
    sender_account: str
    sender_upi_id: str | None = None
    sender_bank: str
    receiver_name: str
    receiver_account: str
    receiver_upi_id: str | None = None
    receiver_bank: str
    transaction_status: str
    risk_level: str
    is_suspicious: bool
    remarks: str | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class TransactionSearchResponse(BaseModel):
    total: int
    records: list[TransactionResponse]


class TransactionSummaryResponse(BaseModel):
    total_transactions: int
    linked_firs: int
    total_amount: float
    average_amount: float
    suspicious_transactions: int
    flagged_transactions: int
    high_risk_transactions: int
    critical_transactions: int


@router.get(
    "/summary",
    response_model=TransactionSummaryResponse,
)
def transaction_summary(
    db: Session = Depends(get_db),
):
    return get_transaction_summary(db)


@router.get(
    "/search",
    response_model=TransactionSearchResponse,
)
def transaction_search(
    query: str | None = Query(
        default=None,
        description=(
            "Search transaction ID, FIR, sender, receiver, "
            "account number, or UPI ID"
        ),
    ),
    district: str | None = Query(default=None),
    crime_type: str | None = Query(default=None),
    transaction_type: str | None = Query(default=None),
    transaction_status: str | None = Query(default=None),
    risk_level: str | None = Query(default=None),
    sender_name: str | None = Query(default=None),
    receiver_name: str | None = Query(default=None),
    sender_bank: str | None = Query(default=None),
    receiver_bank: str | None = Query(default=None),
    is_suspicious: bool | None = Query(default=None),
    minimum_amount: float | None = Query(
        default=None,
        ge=0,
    ),
    maximum_amount: float | None = Query(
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
        minimum_amount is not None
        and maximum_amount is not None
        and minimum_amount > maximum_amount
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "minimum_amount cannot be greater "
                "than maximum_amount."
            ),
        )

    total, records = search_transactions(
        db=db,
        query=query,
        district=district,
        crime_type=crime_type,
        transaction_type=transaction_type,
        transaction_status=transaction_status,
        risk_level=risk_level,
        sender_name=sender_name,
        receiver_name=receiver_name,
        sender_bank=sender_bank,
        receiver_bank=receiver_bank,
        is_suspicious=is_suspicious,
        minimum_amount=minimum_amount,
        maximum_amount=maximum_amount,
        limit=limit,
    )

    return {
        "total": total,
        "records": records,
    }


@router.get(
    "/suspicious",
    response_model=TransactionSearchResponse,
)
def suspicious_transactions(
    limit: int = Query(
        default=20,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    records = get_top_suspicious_transactions(
        db=db,
        limit=limit,
    )

    return {
        "total": len(records),
        "records": records,
    }


@router.get(
    "/fir/{fir_number}",
    response_model=TransactionSearchResponse,
)
def transactions_by_fir(
    fir_number: str,
    limit: int = Query(
        default=100,
        ge=1,
        le=500,
    ),
    db: Session = Depends(get_db),
):
    records = get_transactions_by_fir(
        db=db,
        fir_number=fir_number,
        limit=limit,
    )

    return {
        "total": len(records),
        "records": records,
    }


@router.get(
    "/{transaction_id}",
    response_model=TransactionResponse,
)
def transaction_profile(
    transaction_id: str,
    db: Session = Depends(get_db),
):
    transaction = get_transaction_by_id(
        db=db,
        transaction_id=transaction_id,
    )

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction record not found.",
        )

    return transaction