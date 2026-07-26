from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.investigation_timeline import InvestigationTimeline


def get_timeline_by_fir(
    db: Session,
    fir_number: str,
) -> list[InvestigationTimeline]:
    return (
        db.query(InvestigationTimeline)
        .filter(
            func.lower(
                InvestigationTimeline.fir_number
            )
            == fir_number.strip().lower()
        )
        .order_by(
            InvestigationTimeline.sequence_number.asc(),
            InvestigationTimeline.event_date.asc(),
        )
        .all()
    )


def get_timeline_event_by_id(
    db: Session,
    timeline_id: str,
) -> InvestigationTimeline | None:
    return (
        db.query(InvestigationTimeline)
        .filter(
            func.lower(
                InvestigationTimeline.timeline_id
            )
            == timeline_id.strip().lower()
        )
        .first()
    )


def search_timeline_events(
    db: Session,
    district: str | None = None,
    crime_type: str | None = None,
    event_name: str | None = None,
    event_status: str | None = None,
    assigned_officer: str | None = None,
    limit: int = 100,
) -> tuple[int, list[InvestigationTimeline]]:
    query = db.query(
        InvestigationTimeline
    )

    if district:
        query = query.filter(
            func.lower(
                InvestigationTimeline.district
            ).like(
                f"%{district.strip().lower()}%"
            )
        )

    if crime_type:
        query = query.filter(
            func.lower(
                InvestigationTimeline.crime_type
            ).like(
                f"%{crime_type.strip().lower()}%"
            )
        )

    if event_name:
        query = query.filter(
            func.lower(
                InvestigationTimeline.event_name
            ).like(
                f"%{event_name.strip().lower()}%"
            )
        )

    if event_status:
        query = query.filter(
            func.lower(
                InvestigationTimeline.event_status
            )
            == event_status.strip().lower()
        )

    if assigned_officer:
        query = query.filter(
            func.lower(
                InvestigationTimeline.assigned_officer
            ).like(
                f"%{assigned_officer.strip().lower()}%"
            )
        )

    total = query.count()

    records = (
        query
        .order_by(
            InvestigationTimeline.event_date.desc()
        )
        .limit(limit)
        .all()
    )

    return total, records


def get_pending_cases(
    db: Session,
    days: int = 90,
    limit: int = 100,
) -> list[dict]:
    cutoff_date = date.today() - timedelta(
        days=days
    )

    latest_events = (
        db.query(
            InvestigationTimeline.fir_number,
            func.max(
                InvestigationTimeline.event_date
            ).label("latest_date"),
        )
        .group_by(
            InvestigationTimeline.fir_number
        )
        .subquery()
    )

    records = (
        db.query(
            InvestigationTimeline
        )
        .join(
            latest_events,
            (
                InvestigationTimeline.fir_number
                == latest_events.c.fir_number
            )
            & (
                InvestigationTimeline.event_date
                == latest_events.c.latest_date
            ),
        )
        .filter(
            InvestigationTimeline.event_date
            <= cutoff_date
        )
        .filter(
            func.lower(
                InvestigationTimeline.event_status
            ).in_(
                [
                    "pending",
                    "in progress",
                ]
            )
        )
        .order_by(
            InvestigationTimeline.event_date.asc()
        )
        .limit(limit)
        .all()
    )

    return [
        {
            "fir_number": record.fir_number,
            "district": record.district,
            "crime_type": record.crime_type,
            "last_event": record.event_name,
            "last_event_date": record.event_date,
            "event_status": record.event_status,
            "assigned_officer": record.assigned_officer,
            "pending_days": (
                date.today()
                - record.event_date
            ).days,
        }
        for record in records
    ]


def get_timeline_summary(
    db: Session,
) -> dict:
    total_events = (
        db.query(
            func.count(
                InvestigationTimeline.id
            )
        )
        .scalar()
        or 0
    )

    total_firs = (
        db.query(
            func.count(
                func.distinct(
                    InvestigationTimeline.fir_number
                )
            )
        )
        .scalar()
        or 0
    )

    completed_events = (
        db.query(
            func.count(
                InvestigationTimeline.id
            )
        )
        .filter(
            func.lower(
                InvestigationTimeline.event_status
            )
            == "completed"
        )
        .scalar()
        or 0
    )

    pending_events = (
        db.query(
            func.count(
                InvestigationTimeline.id
            )
        )
        .filter(
            func.lower(
                InvestigationTimeline.event_status
            )
            == "pending"
        )
        .scalar()
        or 0
    )

    in_progress_events = (
        db.query(
            func.count(
                InvestigationTimeline.id
            )
        )
        .filter(
            func.lower(
                InvestigationTimeline.event_status
            )
            == "in progress"
        )
        .scalar()
        or 0
    )

    chargesheets_filed = (
        db.query(
            func.count(
                InvestigationTimeline.id
            )
        )
        .filter(
            func.lower(
                InvestigationTimeline.event_name
            )
            == "chargesheet filed"
        )
        .scalar()
        or 0
    )

    arrests_made = (
        db.query(
            func.count(
                InvestigationTimeline.id
            )
        )
        .filter(
            func.lower(
                InvestigationTimeline.event_name
            )
            == "accused arrested"
        )
        .scalar()
        or 0
    )

    return {
        "total_events": total_events,
        "total_firs": total_firs,
        "completed_events": completed_events,
        "pending_events": pending_events,
        "in_progress_events": in_progress_events,
        "chargesheets_filed": chargesheets_filed,
        "arrests_made": arrests_made,
    }