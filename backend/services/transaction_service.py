from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.financial_transaction import FinancialTransaction


def get_transaction_by_id(
    db: Session,
    transaction_id: str,
) -> FinancialTransaction | None:
    return (
        db.query(FinancialTransaction)
        .filter(
            func.lower(
                FinancialTransaction.transaction_id
            )
            == transaction_id.strip().lower()
        )
        .first()
    )


def get_transactions_by_fir(
    db: Session,
    fir_number: str,
    limit: int = 100,
) -> list[FinancialTransaction]:
    return (
        db.query(FinancialTransaction)
        .filter(
            func.lower(
                FinancialTransaction.fir_number
            )
            == fir_number.strip().lower()
        )
        .order_by(
            FinancialTransaction.transaction_time.desc()
        )
        .limit(limit)
        .all()
    )


def search_transactions(
    db: Session,
    query: str | None = None,
    district: str | None = None,
    crime_type: str | None = None,
    transaction_type: str | None = None,
    transaction_status: str | None = None,
    risk_level: str | None = None,
    sender_name: str | None = None,
    receiver_name: str | None = None,
    sender_bank: str | None = None,
    receiver_bank: str | None = None,
    is_suspicious: bool | None = None,
    minimum_amount: float | None = None,
    maximum_amount: float | None = None,
    limit: int = 50,
) -> tuple[int, list[FinancialTransaction]]:
    transaction_query = db.query(
        FinancialTransaction
    )

    if query:
        pattern = f"%{query.strip().lower()}%"

        transaction_query = transaction_query.filter(
            func.lower(
                FinancialTransaction.transaction_id
            ).like(pattern)
            | func.lower(
                FinancialTransaction.fir_number
            ).like(pattern)
            | func.lower(
                FinancialTransaction.sender_name
            ).like(pattern)
            | func.lower(
                FinancialTransaction.receiver_name
            ).like(pattern)
            | func.lower(
                FinancialTransaction.sender_account
            ).like(pattern)
            | func.lower(
                FinancialTransaction.receiver_account
            ).like(pattern)
            | func.lower(
                FinancialTransaction.sender_upi_id
            ).like(pattern)
            | func.lower(
                FinancialTransaction.receiver_upi_id
            ).like(pattern)
        )

    if district:
        transaction_query = transaction_query.filter(
            func.lower(
                FinancialTransaction.district
            ).like(
                f"%{district.strip().lower()}%"
            )
        )

    if crime_type:
        transaction_query = transaction_query.filter(
            func.lower(
                FinancialTransaction.crime_type
            ).like(
                f"%{crime_type.strip().lower()}%"
            )
        )

    if transaction_type:
        transaction_query = transaction_query.filter(
            func.lower(
                FinancialTransaction.transaction_type
            )
            == transaction_type.strip().lower()
        )

    if transaction_status:
        transaction_query = transaction_query.filter(
            func.lower(
                FinancialTransaction.transaction_status
            )
            == transaction_status.strip().lower()
        )

    if risk_level:
        transaction_query = transaction_query.filter(
            func.lower(
                FinancialTransaction.risk_level
            )
            == risk_level.strip().lower()
        )

    if sender_name:
        transaction_query = transaction_query.filter(
            func.lower(
                FinancialTransaction.sender_name
            ).like(
                f"%{sender_name.strip().lower()}%"
            )
        )

    if receiver_name:
        transaction_query = transaction_query.filter(
            func.lower(
                FinancialTransaction.receiver_name
            ).like(
                f"%{receiver_name.strip().lower()}%"
            )
        )

    if sender_bank:
        transaction_query = transaction_query.filter(
            func.lower(
                FinancialTransaction.sender_bank
            ).like(
                f"%{sender_bank.strip().lower()}%"
            )
        )

    if receiver_bank:
        transaction_query = transaction_query.filter(
            func.lower(
                FinancialTransaction.receiver_bank
            ).like(
                f"%{receiver_bank.strip().lower()}%"
            )
        )

    if is_suspicious is not None:
        transaction_query = transaction_query.filter(
            FinancialTransaction.is_suspicious
            == is_suspicious
        )

    if minimum_amount is not None:
        transaction_query = transaction_query.filter(
            FinancialTransaction.amount
            >= minimum_amount
        )

    if maximum_amount is not None:
        transaction_query = transaction_query.filter(
            FinancialTransaction.amount
            <= maximum_amount
        )

    total = transaction_query.count()

    records = (
        transaction_query
        .order_by(
            FinancialTransaction.transaction_time.desc()
        )
        .limit(limit)
        .all()
    )

    return total, records


def get_transaction_summary(
    db: Session,
) -> dict:
    total_transactions = (
        db.query(
            func.count(
                FinancialTransaction.id
            )
        )
        .scalar()
        or 0
    )

    linked_firs = (
        db.query(
            func.count(
                func.distinct(
                    FinancialTransaction.fir_number
                )
            )
        )
        .scalar()
        or 0
    )

    total_amount = (
        db.query(
            func.sum(
                FinancialTransaction.amount
            )
        )
        .scalar()
        or 0.0
    )

    suspicious_transactions = (
        db.query(
            func.count(
                FinancialTransaction.id
            )
        )
        .filter(
            FinancialTransaction.is_suspicious
            .is_(True)
        )
        .scalar()
        or 0
    )

    flagged_transactions = (
        db.query(
            func.count(
                FinancialTransaction.id
            )
        )
        .filter(
            func.lower(
                FinancialTransaction.transaction_status
            )
            == "flagged"
        )
        .scalar()
        or 0
    )

    high_risk_transactions = (
        db.query(
            func.count(
                FinancialTransaction.id
            )
        )
        .filter(
            func.lower(
                FinancialTransaction.risk_level
            )
            == "high"
        )
        .scalar()
        or 0
    )

    critical_transactions = (
        db.query(
            func.count(
                FinancialTransaction.id
            )
        )
        .filter(
            func.lower(
                FinancialTransaction.risk_level
            )
            == "critical"
        )
        .scalar()
        or 0
    )

    average_amount = (
        db.query(
            func.avg(
                FinancialTransaction.amount
            )
        )
        .scalar()
        or 0.0
    )

    return {
        "total_transactions": total_transactions,
        "linked_firs": linked_firs,
        "total_amount": round(
            float(total_amount),
            2,
        ),
        "average_amount": round(
            float(average_amount),
            2,
        ),
        "suspicious_transactions": (
            suspicious_transactions
        ),
        "flagged_transactions": (
            flagged_transactions
        ),
        "high_risk_transactions": (
            high_risk_transactions
        ),
        "critical_transactions": (
            critical_transactions
        ),
    }


def get_top_suspicious_transactions(
    db: Session,
    limit: int = 20,
) -> list[FinancialTransaction]:
    return (
        db.query(FinancialTransaction)
        .filter(
            FinancialTransaction.is_suspicious
            .is_(True)
        )
        .order_by(
            FinancialTransaction.amount.desc()
        )
        .limit(limit)
        .all()
    )