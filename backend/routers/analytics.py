from collections import Counter
from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.crime import Crime


router = APIRouter(
    prefix="/api/analytics",
    tags=["Crime Analytics"],
)


@router.get("/summary")
def analytics_summary(db: Session = Depends(get_db)):
    crimes = db.query(Crime).all()

    total_crimes = len(crimes)

    closed_cases = sum(
        1
        for crime in crimes
        if crime.investigation_status == "Closed"
    )

    open_cases = total_crimes - closed_cases

    crime_types = Counter(
        crime.crime_type
        for crime in crimes
        if crime.crime_type
    )

    districts = Counter(
        crime.district
        for crime in crimes
        if crime.district
    )

    weapons = Counter()

    for crime in crimes:
        if not crime.evidence:
            continue

        prefix = "Weapon information recorded:"

        if prefix in crime.evidence:
            weapon = (
                crime.evidence
                .split(prefix, 1)[1]
                .split(".", 1)[0]
                .strip()
            )

            if weapon:
                weapons[weapon] += 1

    monthly_counts = Counter()

    for crime in crimes:
        if crime.incident_date:
            month_key = crime.incident_date.strftime("%Y-%m")
            monthly_counts[month_key] += 1

    return {
        "total_crimes": total_crimes,
        "closed_cases": closed_cases,
        "open_cases": open_cases,
        "closure_rate": round(
            (closed_cases / total_crimes) * 100,
            2,
        ) if total_crimes else 0,
        "top_crime_types": [
            {
                "name": name,
                "count": count,
            }
            for name, count in crime_types.most_common(10)
        ],
        "top_districts": [
            {
                "name": name,
                "count": count,
            }
            for name, count in districts.most_common(10)
        ],
        "top_weapons": [
            {
                "name": name,
                "count": count,
            }
            for name, count in weapons.most_common(10)
        ],
        "monthly_trend": [
            {
                "month": month,
                "count": monthly_counts[month],
            }
            for month in sorted(monthly_counts)
        ],
    }


@router.get("/crime-types")
def crime_type_statistics(db: Session = Depends(get_db)):
    crimes = db.query(Crime).all()

    counts = Counter(
        crime.crime_type
        for crime in crimes
        if crime.crime_type
    )

    return {
        "data": [
            {
                "crime_type": crime_type,
                "count": count,
            }
            for crime_type, count in counts.most_common()
        ]
    }


@router.get("/districts")
def district_statistics(db: Session = Depends(get_db)):
    crimes = db.query(Crime).all()

    counts = Counter(
        crime.district
        for crime in crimes
        if crime.district
    )

    return {
        "data": [
            {
                "district": district,
                "count": count,
            }
            for district, count in counts.most_common()
        ]
    }


@router.get("/status")
def status_statistics(db: Session = Depends(get_db)):
    crimes = db.query(Crime).all()

    counts = Counter(
        crime.investigation_status
        for crime in crimes
        if crime.investigation_status
    )

    return {
        "data": [
            {
                "status": status,
                "count": count,
            }
            for status, count in counts.items()
        ]
    }