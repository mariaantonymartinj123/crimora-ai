from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.call_detail_record import CallDetailRecord


def get_cdr_by_id(
    db: Session,
    call_id: str,
) -> CallDetailRecord | None:
    return (
        db.query(CallDetailRecord)
        .filter(
            func.lower(
                CallDetailRecord.call_id
            )
            == call_id.strip().lower()
        )
        .first()
    )


def get_cdr_by_fir(
    db: Session,
    fir_number: str,
    limit: int = 200,
) -> list[CallDetailRecord]:
    return (
        db.query(CallDetailRecord)
        .filter(
            func.lower(
                CallDetailRecord.fir_number
            )
            == fir_number.strip().lower()
        )
        .order_by(
            CallDetailRecord.call_time.desc()
        )
        .limit(limit)
        .all()
    )


def search_cdr(
    db: Session,
    query: str | None = None,
    district: str | None = None,
    crime_type: str | None = None,
    caller_name: str | None = None,
    caller_number: str | None = None,
    receiver_name: str | None = None,
    receiver_number: str | None = None,
    call_type: str | None = None,
    network_provider: str | None = None,
    tower_location: str | None = None,
    imei_number: str | None = None,
    risk_level: str | None = None,
    is_frequent_contact: bool | None = None,
    location_match: bool | None = None,
    is_suspicious: bool | None = None,
    minimum_duration: int | None = None,
    maximum_duration: int | None = None,
    limit: int = 50,
) -> tuple[int, list[CallDetailRecord]]:
    cdr_query = db.query(
        CallDetailRecord
    )

    if query:
        pattern = f"%{query.strip().lower()}%"

        cdr_query = cdr_query.filter(
            func.lower(
                CallDetailRecord.call_id
            ).like(pattern)
            | func.lower(
                CallDetailRecord.fir_number
            ).like(pattern)
            | func.lower(
                CallDetailRecord.caller_name
            ).like(pattern)
            | func.lower(
                CallDetailRecord.caller_number
            ).like(pattern)
            | func.lower(
                CallDetailRecord.receiver_name
            ).like(pattern)
            | func.lower(
                CallDetailRecord.receiver_number
            ).like(pattern)
            | func.lower(
                CallDetailRecord.imei_number
            ).like(pattern)
        )

    if district:
        cdr_query = cdr_query.filter(
            func.lower(
                CallDetailRecord.district
            ).like(
                f"%{district.strip().lower()}%"
            )
        )

    if crime_type:
        cdr_query = cdr_query.filter(
            func.lower(
                CallDetailRecord.crime_type
            ).like(
                f"%{crime_type.strip().lower()}%"
            )
        )

    if caller_name:
        cdr_query = cdr_query.filter(
            func.lower(
                CallDetailRecord.caller_name
            ).like(
                f"%{caller_name.strip().lower()}%"
            )
        )

    if caller_number:
        cdr_query = cdr_query.filter(
            func.lower(
                CallDetailRecord.caller_number
            ).like(
                f"%{caller_number.strip().lower()}%"
            )
        )

    if receiver_name:
        cdr_query = cdr_query.filter(
            func.lower(
                CallDetailRecord.receiver_name
            ).like(
                f"%{receiver_name.strip().lower()}%"
            )
        )

    if receiver_number:
        cdr_query = cdr_query.filter(
            func.lower(
                CallDetailRecord.receiver_number
            ).like(
                f"%{receiver_number.strip().lower()}%"
            )
        )

    if call_type:
        cdr_query = cdr_query.filter(
            func.lower(
                CallDetailRecord.call_type
            )
            == call_type.strip().lower()
        )

    if network_provider:
        cdr_query = cdr_query.filter(
            func.lower(
                CallDetailRecord.network_provider
            )
            == network_provider.strip().lower()
        )

    if tower_location:
        cdr_query = cdr_query.filter(
            func.lower(
                CallDetailRecord.tower_location
            ).like(
                f"%{tower_location.strip().lower()}%"
            )
        )

    if imei_number:
        cdr_query = cdr_query.filter(
            func.lower(
                CallDetailRecord.imei_number
            ).like(
                f"%{imei_number.strip().lower()}%"
            )
        )

    if risk_level:
        cdr_query = cdr_query.filter(
            func.lower(
                CallDetailRecord.risk_level
            )
            == risk_level.strip().lower()
        )

    if is_frequent_contact is not None:
        cdr_query = cdr_query.filter(
            CallDetailRecord.is_frequent_contact
            == is_frequent_contact
        )

    if location_match is not None:
        cdr_query = cdr_query.filter(
            CallDetailRecord.location_match
            == location_match
        )

    if is_suspicious is not None:
        cdr_query = cdr_query.filter(
            CallDetailRecord.is_suspicious
            == is_suspicious
        )

    if minimum_duration is not None:
        cdr_query = cdr_query.filter(
            CallDetailRecord.duration_seconds
            >= minimum_duration
        )

    if maximum_duration is not None:
        cdr_query = cdr_query.filter(
            CallDetailRecord.duration_seconds
            <= maximum_duration
        )

    total = cdr_query.count()

    records = (
        cdr_query
        .order_by(
            CallDetailRecord.call_time.desc()
        )
        .limit(limit)
        .all()
    )

    return total, records


def get_cdr_summary(
    db: Session,
) -> dict:
    total_records = (
        db.query(
            func.count(
                CallDetailRecord.id
            )
        )
        .scalar()
        or 0
    )

    linked_firs = (
        db.query(
            func.count(
                func.distinct(
                    CallDetailRecord.fir_number
                )
            )
        )
        .scalar()
        or 0
    )

    suspicious_calls = (
        db.query(
            func.count(
                CallDetailRecord.id
            )
        )
        .filter(
            CallDetailRecord.is_suspicious
            .is_(True)
        )
        .scalar()
        or 0
    )

    frequent_contacts = (
        db.query(
            func.count(
                CallDetailRecord.id
            )
        )
        .filter(
            CallDetailRecord.is_frequent_contact
            .is_(True)
        )
        .scalar()
        or 0
    )

    location_matches = (
        db.query(
            func.count(
                CallDetailRecord.id
            )
        )
        .filter(
            CallDetailRecord.location_match
            .is_(True)
        )
        .scalar()
        or 0
    )

    high_risk_calls = (
        db.query(
            func.count(
                CallDetailRecord.id
            )
        )
        .filter(
            func.lower(
                CallDetailRecord.risk_level
            )
            == "high"
        )
        .scalar()
        or 0
    )

    critical_calls = (
        db.query(
            func.count(
                CallDetailRecord.id
            )
        )
        .filter(
            func.lower(
                CallDetailRecord.risk_level
            )
            == "critical"
        )
        .scalar()
        or 0
    )

    average_duration = (
        db.query(
            func.avg(
                CallDetailRecord.duration_seconds
            )
        )
        .scalar()
        or 0.0
    )

    return {
        "total_records": total_records,
        "linked_firs": linked_firs,
        "suspicious_calls": suspicious_calls,
        "frequent_contacts": frequent_contacts,
        "location_matches": location_matches,
        "high_risk_calls": high_risk_calls,
        "critical_calls": critical_calls,
        "average_duration_seconds": round(
            float(average_duration),
            2,
        ),
    }


def get_top_suspicious_calls(
    db: Session,
    limit: int = 20,
) -> list[CallDetailRecord]:
    return (
        db.query(CallDetailRecord)
        .filter(
            CallDetailRecord.is_suspicious
            .is_(True)
        )
        .order_by(
            CallDetailRecord.duration_seconds.desc()
        )
        .limit(limit)
        .all()
    )


def get_frequent_contact_links(
    db: Session,
    limit: int = 50,
) -> list[dict]:
    results = (
        db.query(
            CallDetailRecord.caller_number,
            CallDetailRecord.receiver_number,
            func.count(
                CallDetailRecord.id
            ).label("call_count"),
            func.sum(
                CallDetailRecord.duration_seconds
            ).label("total_duration"),
        )
        .group_by(
            CallDetailRecord.caller_number,
            CallDetailRecord.receiver_number,
        )
        .having(
            func.count(
                CallDetailRecord.id
            ) > 1
        )
        .order_by(
            func.count(
                CallDetailRecord.id
            ).desc()
        )
        .limit(limit)
        .all()
    )

    return [
        {
            "caller_number": caller_number,
            "receiver_number": receiver_number,
            "call_count": call_count,
            "total_duration_seconds": (
                total_duration or 0
            ),
        }
        for (
            caller_number,
            receiver_number,
            call_count,
            total_duration,
        ) in results
    ]