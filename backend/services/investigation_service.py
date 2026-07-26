from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.call_detail_record import CallDetailRecord
from backend.models.cctv_record import CCTVRecord
from backend.models.financial_transaction import FinancialTransaction
from backend.models.investigation_timeline import InvestigationTimeline
from backend.models.vehicle import Vehicle
from backend.models.victim import Victim


def model_to_dict(record) -> dict:
    return {
        column.name: getattr(record, column.name)
        for column in record.__table__.columns
    }


def get_complete_investigation(
    db: Session,
    fir_number: str,
) -> dict:
    normalized_fir = fir_number.strip().lower()

    victims = (
        db.query(Victim)
        .filter(
            func.lower(Victim.fir_number)
            == normalized_fir
        )
        .all()
    )

    timeline = (
        db.query(InvestigationTimeline)
        .filter(
            func.lower(
                InvestigationTimeline.fir_number
            )
            == normalized_fir
        )
        .order_by(
            InvestigationTimeline.sequence_number.asc()
        )
        .all()
    )

    vehicles = (
        db.query(Vehicle)
        .filter(
            func.lower(Vehicle.fir_number)
            == normalized_fir
        )
        .all()
    )

    cctv_records = (
        db.query(CCTVRecord)
        .filter(
            func.lower(CCTVRecord.fir_number)
            == normalized_fir
        )
        .order_by(
            CCTVRecord.captured_at.asc()
        )
        .all()
    )

    transactions = (
        db.query(FinancialTransaction)
        .filter(
            func.lower(
                FinancialTransaction.fir_number
            )
            == normalized_fir
        )
        .order_by(
            FinancialTransaction.transaction_time.asc()
        )
        .all()
    )

    call_records = (
        db.query(CallDetailRecord)
        .filter(
            func.lower(
                CallDetailRecord.fir_number
            )
            == normalized_fir
        )
        .order_by(
            CallDetailRecord.call_time.asc()
        )
        .all()
    )

    total_records = (
        len(victims)
        + len(timeline)
        + len(vehicles)
        + len(cctv_records)
        + len(transactions)
        + len(call_records)
    )

    suspicious_transactions = sum(
        1
        for record in transactions
        if record.is_suspicious
    )

    suspicious_calls = sum(
        1
        for record in call_records
        if record.is_suspicious
    )

    verified_cctv = sum(
        1
        for record in cctv_records
        if record.evidence_status.lower()
        in {"verified", "matched"}
    )

    return {
        "fir_number": fir_number.upper(),
        "records_found": total_records,
        "summary": {
            "victims": len(victims),
            "timeline_events": len(timeline),
            "vehicles": len(vehicles),
            "cctv_records": len(cctv_records),
            "transactions": len(transactions),
            "call_records": len(call_records),
            "suspicious_transactions": (
                suspicious_transactions
            ),
            "suspicious_calls": suspicious_calls,
            "verified_cctv_evidence": verified_cctv,
        },
        "victims": [
            model_to_dict(record)
            for record in victims
        ],
        "timeline": [
            model_to_dict(record)
            for record in timeline
        ],
        "vehicles": [
            model_to_dict(record)
            for record in vehicles
        ],
        "cctv": [
            model_to_dict(record)
            for record in cctv_records
        ],
        "transactions": [
            model_to_dict(record)
            for record in transactions
        ],
        "call_detail_records": [
            model_to_dict(record)
            for record in call_records
        ],
    }