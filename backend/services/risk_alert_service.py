from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.call_detail_record import CallDetailRecord
from backend.models.cctv_record import CCTVRecord
from backend.models.criminal_history import CriminalHistory
from backend.models.financial_transaction import FinancialTransaction
from backend.models.investigation_timeline import InvestigationTimeline
from backend.models.vehicle import Vehicle


def calculate_alert_level(score: int) -> str:
    if score >= 80:
        return "Critical"

    if score >= 60:
        return "High"

    if score >= 35:
        return "Medium"

    return "Low"


def build_fir_risk_alert(
    db: Session,
    fir_number: str,
) -> dict:
    normalized_fir = fir_number.strip().lower()
    display_fir = fir_number.strip().upper()

    suspicious_calls = (
        db.query(CallDetailRecord)
        .filter(
            func.lower(
                CallDetailRecord.fir_number
            )
            == normalized_fir
        )
        .filter(
            CallDetailRecord.is_suspicious.is_(True)
        )
        .all()
    )

    suspicious_transactions = (
        db.query(FinancialTransaction)
        .filter(
            func.lower(
                FinancialTransaction.fir_number
            )
            == normalized_fir
        )
        .filter(
            FinancialTransaction.is_suspicious.is_(True)
        )
        .all()
    )

    critical_transactions = [
        record
        for record in suspicious_transactions
        if str(record.risk_level).lower()
        == "critical"
    ]

    matched_cctv = (
        db.query(CCTVRecord)
        .filter(
            func.lower(CCTVRecord.fir_number)
            == normalized_fir
        )
        .filter(
            func.lower(
                CCTVRecord.evidence_status
            ).in_(
                [
                    "verified",
                    "matched",
                ]
            )
        )
        .all()
    )

    number_plate_detections = (
        db.query(CCTVRecord)
        .filter(
            func.lower(CCTVRecord.fir_number)
            == normalized_fir
        )
        .filter(
            CCTVRecord.number_plate_detected.is_(True)
        )
        .all()
    )

    linked_vehicles = (
        db.query(Vehicle)
        .filter(
            func.lower(Vehicle.fir_number)
            == normalized_fir
        )
        .all()
    )

    high_risk_vehicles = [
        vehicle
        for vehicle in linked_vehicles
        if str(vehicle.vehicle_status).lower()
        in {
            "stolen",
            "suspected",
            "under surveillance",
        }
    ]

    criminal_records = (
        db.query(CriminalHistory)
        .filter(
            func.lower(
                CriminalHistory.fir_number
            )
            == normalized_fir
        )
        .all()
    )

    critical_offenders = [
        record
        for record in criminal_records
        if str(
            getattr(
                record,
                "risk_level",
                "",
            )
        ).lower()
        == "critical"
        or float(
            getattr(
                record,
                "risk_score",
                0,
            )
            or 0
        )
        >= 80
    ]

    timeline_records = (
        db.query(InvestigationTimeline)
        .filter(
            func.lower(
                InvestigationTimeline.fir_number
            )
            == normalized_fir
        )
        .order_by(
            InvestigationTimeline.sequence_number.desc()
        )
        .all()
    )

    latest_event = (
        timeline_records[0]
        if timeline_records
        else None
    )

    investigation_pending = bool(
        latest_event
        and str(
            latest_event.event_status
        ).lower()
        in {
            "pending",
            "in progress",
        }
    )

    score = 0
    alert_reasons: list[str] = []
    recommended_actions: list[str] = []

    if suspicious_calls:
        score += min(
            len(suspicious_calls) * 8,
            24,
        )

        alert_reasons.append(
            f"{len(suspicious_calls)} suspicious "
            "call-detail record(s) detected."
        )

        recommended_actions.append(
            "Review frequent contacts, tower locations "
            "and IMEI links."
        )

    if suspicious_transactions:
        score += min(
            len(suspicious_transactions) * 8,
            24,
        )

        alert_reasons.append(
            f"{len(suspicious_transactions)} suspicious "
            "financial transaction(s) detected."
        )

        recommended_actions.append(
            "Trace sender and receiver accounts and "
            "request financial verification."
        )

    if critical_transactions:
        score += 12

        alert_reasons.append(
            f"{len(critical_transactions)} critical-risk "
            "transaction(s) detected."
        )

    if matched_cctv:
        score += min(
            len(matched_cctv) * 5,
            15,
        )

        alert_reasons.append(
            f"{len(matched_cctv)} verified or matched "
            "CCTV evidence record(s) found."
        )

        recommended_actions.append(
            "Secure original CCTV footage and verify "
            "the evidence chain of custody."
        )

    if number_plate_detections:
        score += 8

        alert_reasons.append(
            f"{len(number_plate_detections)} number-plate "
            "detection record(s) found."
        )

        recommended_actions.append(
            "Cross-check detected number plates with "
            "vehicle registration records."
        )

    if high_risk_vehicles:
        score += min(
            len(high_risk_vehicles) * 8,
            16,
        )

        alert_reasons.append(
            f"{len(high_risk_vehicles)} high-risk "
            "vehicle record(s) linked to the FIR."
        )

        recommended_actions.append(
            "Initiate vehicle verification, surveillance "
            "or seizure review."
        )

    if critical_offenders:
        score += 20

        alert_reasons.append(
            f"{len(critical_offenders)} critical-risk "
            "offender record(s) linked to the FIR."
        )

        recommended_actions.append(
            "Review criminal history and consider enhanced "
            "officer-safety precautions."
        )

    if investigation_pending:
        score += 10

        alert_reasons.append(
            "The latest investigation event remains "
            f"{latest_event.event_status}."
        )

        recommended_actions.append(
            "Review pending investigation actions and "
            "assign follow-up responsibility."
        )

    score = min(score, 100)

    if not alert_reasons:
        alert_reasons.append(
            "No major risk indicators were detected "
            "from the currently linked records."
        )

    if not recommended_actions:
        recommended_actions.append(
            "Continue standard investigation monitoring."
        )

    return {
        "fir_number": display_fir,
        "risk_score": score,
        "alert_level": calculate_alert_level(
            score
        ),
        "alert_reasons": alert_reasons,
        "recommended_actions": list(
            dict.fromkeys(
                recommended_actions
            )
        ),
        "indicators": {
            "suspicious_calls": len(
                suspicious_calls
            ),
            "suspicious_transactions": len(
                suspicious_transactions
            ),
            "critical_transactions": len(
                critical_transactions
            ),
            "verified_cctv_records": len(
                matched_cctv
            ),
            "number_plate_detections": len(
                number_plate_detections
            ),
            "high_risk_vehicles": len(
                high_risk_vehicles
            ),
            "critical_offenders": len(
                critical_offenders
            ),
            "investigation_pending": (
                investigation_pending
            ),
        },
    }