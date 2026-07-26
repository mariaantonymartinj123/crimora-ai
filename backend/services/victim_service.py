from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.victim import Victim


def serialize_victim(victim: Victim) -> dict:
    return {
        "id": victim.id,
        "victim_id": victim.victim_id,
        "victim_name": victim.victim_name,
        "age": victim.age,
        "gender": victim.gender,
        "occupation": victim.occupation,
        "district": victim.district,
        "fir_number": victim.fir_number,
        "crime_type": victim.crime_type,
        "relationship_to_case": victim.relationship_to_case,
        "injury_level": victim.injury_level,
        "victim_status": victim.victim_status,
        "vulnerability_type": victim.vulnerability_type,
        "support_status": victim.support_status,
        "identity_protected": victim.identity_protected,
    }


def get_victim_by_id(
    db: Session,
    victim_id: str,
) -> Victim | None:
    return (
        db.query(Victim)
        .filter(
            func.lower(Victim.victim_id)
            == victim_id.lower().strip()
        )
        .first()
    )


def get_victims_by_fir(
    db: Session,
    fir_number: str,
    limit: int = 100,
) -> list[Victim]:
    return (
        db.query(Victim)
        .filter(
            func.lower(Victim.fir_number)
            == fir_number.lower().strip()
        )
        .limit(limit)
        .all()
    )


def search_victims(
    db: Session,
    query: str | None = None,
    district: str | None = None,
    crime_type: str | None = None,
    gender: str | None = None,
    minimum_age: int | None = None,
    maximum_age: int | None = None,
    injury_level: str | None = None,
    victim_status: str | None = None,
    vulnerability_type: str | None = None,
    identity_protected: bool | None = None,
    limit: int = 50,
) -> tuple[int, list[Victim]]:
    victim_query = db.query(Victim)

    if query:
        pattern = f"%{query.strip().lower()}%"

        victim_query = victim_query.filter(
            func.lower(
                Victim.victim_name
            ).like(pattern)
            | func.lower(
                Victim.victim_id
            ).like(pattern)
            | func.lower(
                Victim.fir_number
            ).like(pattern)
        )

    if district:
        victim_query = victim_query.filter(
            func.lower(
                Victim.district
            ).like(
                f"%{district.strip().lower()}%"
            )
        )

    if crime_type:
        victim_query = victim_query.filter(
            func.lower(
                Victim.crime_type
            ).like(
                f"%{crime_type.strip().lower()}%"
            )
        )

    if gender:
        victim_query = victim_query.filter(
            func.lower(Victim.gender)
            == gender.strip().lower()
        )

    if minimum_age is not None:
        victim_query = victim_query.filter(
            Victim.age >= minimum_age
        )

    if maximum_age is not None:
        victim_query = victim_query.filter(
            Victim.age <= maximum_age
        )

    if injury_level:
        victim_query = victim_query.filter(
            func.lower(
                Victim.injury_level
            )
            == injury_level.strip().lower()
        )

    if victim_status:
        victim_query = victim_query.filter(
            func.lower(
                Victim.victim_status
            )
            == victim_status.strip().lower()
        )

    if vulnerability_type:
        victim_query = victim_query.filter(
            func.lower(
                Victim.vulnerability_type
            ).like(
                f"%{vulnerability_type.strip().lower()}%"
            )
        )

    if identity_protected is not None:
        victim_query = victim_query.filter(
            Victim.identity_protected
            == identity_protected
        )

    total = victim_query.count()

    records = (
        victim_query
        .order_by(
            Victim.victim_id.asc()
        )
        .limit(limit)
        .all()
    )

    return total, records


def get_victim_summary(
    db: Session,
) -> dict:
    total_victims = db.query(
        func.count(Victim.id)
    ).scalar() or 0

    child_victims = (
        db.query(
            func.count(Victim.id)
        )
        .filter(
            Victim.age < 18
        )
        .scalar()
        or 0
    )

    senior_citizens = (
        db.query(
            func.count(Victim.id)
        )
        .filter(
            Victim.age >= 60
        )
        .scalar()
        or 0
    )

    female_victims = (
        db.query(
            func.count(Victim.id)
        )
        .filter(
            func.lower(Victim.gender)
            == "female"
        )
        .scalar()
        or 0
    )

    male_victims = (
        db.query(
            func.count(Victim.id)
        )
        .filter(
            func.lower(Victim.gender)
            == "male"
        )
        .scalar()
        or 0
    )

    protected_identities = (
        db.query(
            func.count(Victim.id)
        )
        .filter(
            Victim.identity_protected
            .is_(True)
        )
        .scalar()
        or 0
    )

    deceased_victims = (
        db.query(
            func.count(Victim.id)
        )
        .filter(
            func.lower(
                Victim.victim_status
            )
            == "deceased"
        )
        .scalar()
        or 0
    )

    severe_injury_cases = (
        db.query(
            func.count(Victim.id)
        )
        .filter(
            func.lower(
                Victim.injury_level
            )
            .in_(
                [
                    "severe",
                    "fatal",
                ]
            )
        )
        .scalar()
        or 0
    )

    return {
        "total_victims": total_victims,
        "child_victims": child_victims,
        "senior_citizens": senior_citizens,
        "female_victims": female_victims,
        "male_victims": male_victims,
        "protected_identities": protected_identities,
        "deceased_victims": deceased_victims,
        "severe_injury_cases": severe_injury_cases,
    }


def get_repeat_victim_names(
    db: Session,
    limit: int = 50,
) -> list[dict]:
    results = (
        db.query(
            Victim.victim_name,
            func.count(
                Victim.id
            ).label("case_count"),
        )
        .group_by(
            Victim.victim_name
        )
        .having(
            func.count(
                Victim.id
            ) > 1
        )
        .order_by(
            func.count(
                Victim.id
            ).desc()
        )
        .limit(limit)
        .all()
    )

    return [
        {
            "victim_name": name,
            "case_count": case_count,
        }
        for name, case_count in results
    ]