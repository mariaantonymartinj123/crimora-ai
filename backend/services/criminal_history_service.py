from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from backend.models.criminal_history import CriminalHistory


def search_criminal_history(
    db: Session,
    query: str | None = None,
    criminal_id: str | None = None,
    fir_number: str | None = None,
    district: str | None = None,
    risk_level: str | None = None,
    arrest_status: str | None = None,
    repeat_only: bool = False,
    limit: int = 100,
):
    database_query = db.query(
        CriminalHistory
    )

    if query:
        cleaned_query = query.strip()

        database_query = database_query.filter(
            or_(
                CriminalHistory.criminal_name.ilike(
                    f"%{cleaned_query}%"
                ),
                CriminalHistory.criminal_id.ilike(
                    f"%{cleaned_query}%"
                ),
                CriminalHistory.fir_number.ilike(
                    f"%{cleaned_query}%"
                ),
                CriminalHistory.crime_type.ilike(
                    f"%{cleaned_query}%"
                ),
                CriminalHistory.district.ilike(
                    f"%{cleaned_query}%"
                ),
            )
        )

    if criminal_id:
        database_query = database_query.filter(
            CriminalHistory.criminal_id
            == criminal_id
        )

    if fir_number:
        database_query = database_query.filter(
            CriminalHistory.fir_number
            == fir_number
        )

    if district:
        database_query = database_query.filter(
            CriminalHistory.district.ilike(
                f"%{district.strip()}%"
            )
        )

    if risk_level:
        database_query = database_query.filter(
            func.lower(
                CriminalHistory.risk_level
            )
            == risk_level.strip().lower()
        )

    if arrest_status:
        database_query = database_query.filter(
            func.lower(
                CriminalHistory.arrest_status
            )
            == arrest_status.strip().lower()
        )

    if repeat_only:
        database_query = database_query.filter(
            CriminalHistory.total_cases > 1
        )

    return (
        database_query
        .order_by(
            CriminalHistory.risk_score.desc(),
            CriminalHistory.incident_date.desc(),
        )
        .limit(limit)
        .all()
    )


def get_offender_profile(
    db: Session,
    criminal_id: str,
):
    records = (
        db.query(CriminalHistory)
        .filter(
            CriminalHistory.criminal_id
            == criminal_id
        )
        .order_by(
            CriminalHistory.incident_date.desc()
        )
        .all()
    )

    if not records:
        return None

    latest = records[0]

    return {
        "criminal_id": latest.criminal_id,
        "criminal_name": latest.criminal_name,
        "age": latest.age,
        "gender": latest.gender,
        "home_district": latest.home_district,
        "total_cases": latest.total_cases,
        "convictions": latest.convictions,
        "violent_cases": latest.violent_cases,
        "serious_cases": latest.serious_cases,
        "risk_score": latest.risk_score,
        "risk_level": latest.risk_level,
        "history": records,
    }


def get_repeat_offenders(
    db: Session,
    minimum_cases: int = 2,
    limit: int = 100,
):
    subquery = (
        db.query(
            CriminalHistory.criminal_id.label(
                "criminal_id"
            ),
            func.max(
                CriminalHistory.criminal_name
            ).label(
                "criminal_name"
            ),
            func.max(
                CriminalHistory.total_cases
            ).label(
                "total_cases"
            ),
            func.max(
                CriminalHistory.risk_score
            ).label(
                "risk_score"
            ),
            func.max(
                CriminalHistory.risk_level
            ).label(
                "risk_level"
            ),
            func.max(
                CriminalHistory.home_district
            ).label(
                "home_district"
            ),
        )
        .filter(
            CriminalHistory.total_cases
            >= minimum_cases
        )
        .group_by(
            CriminalHistory.criminal_id
        )
        .subquery()
    )

    rows = (
        db.query(subquery)
        .order_by(
            subquery.c.total_cases.desc(),
            subquery.c.risk_score.desc(),
        )
        .limit(limit)
        .all()
    )

    return [
        {
            "criminal_id": row.criminal_id,
            "criminal_name": row.criminal_name,
            "total_cases": row.total_cases,
            "risk_score": row.risk_score,
            "risk_level": row.risk_level,
            "home_district": row.home_district,
        }
        for row in rows
    ]


def get_criminal_history_summary(
    db: Session,
):
    total_records = (
        db.query(CriminalHistory)
        .count()
    )

    unique_offenders = (
        db.query(
            func.count(
                func.distinct(
                    CriminalHistory.criminal_id
                )
            )
        )
        .scalar()
        or 0
    )

    repeat_offenders = (
        db.query(
            func.count(
                func.distinct(
                    CriminalHistory.criminal_id
                )
            )
        )
        .filter(
            CriminalHistory.total_cases > 1
        )
        .scalar()
        or 0
    )

    high_risk_offenders = (
        db.query(
            func.count(
                func.distinct(
                    CriminalHistory.criminal_id
                )
            )
        )
        .filter(
            CriminalHistory.risk_level.in_(
                [
                    "High",
                    "Critical",
                ]
            )
        )
        .scalar()
        or 0
    )

    wanted_offenders = (
        db.query(
            func.count(
                func.distinct(
                    CriminalHistory.criminal_id
                )
            )
        )
        .filter(
            CriminalHistory.arrest_status.in_(
                [
                    "Wanted",
                    "Absconding",
                ]
            )
        )
        .scalar()
        or 0
    )

    return {
        "total_history_records": total_records,
        "unique_offenders": unique_offenders,
        "repeat_offenders": repeat_offenders,
        "high_risk_offenders": high_risk_offenders,
        "wanted_or_absconding": wanted_offenders,
    }