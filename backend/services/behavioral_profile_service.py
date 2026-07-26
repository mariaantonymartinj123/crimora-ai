from __future__ import annotations

from collections import Counter

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.criminal_history import CriminalHistory


VIOLENT_KEYWORDS = {
    "murder",
    "homicide",
    "assault",
    "robbery",
    "kidnapping",
    "rape",
    "sexual assault",
    "weapon",
    "firearm",
}

FINANCIAL_KEYWORDS = {
    "fraud",
    "identity theft",
    "cyber",
    "forgery",
    "cheating",
    "financial",
}

PROPERTY_KEYWORDS = {
    "burglary",
    "theft",
    "vehicle stolen",
    "robbery",
    "property",
}

ORGANIZED_KEYWORDS = {
    "gang",
    "organized",
    "trafficking",
    "smuggling",
    "drug",
    "extortion",
}


def serialize_record(
    record: CriminalHistory,
) -> dict:
    return {
        column.name: getattr(
            record,
            column.name,
        )
        for column in record.__table__.columns
    }


def classify_behavior(
    crime_types: list[str],
    total_cases: int,
    risk_score: float,
) -> list[str]:
    normalized = [
        str(value).lower()
        for value in crime_types
        if value
    ]

    classifications: list[str] = []

    if any(
        keyword in crime
        for crime in normalized
        for keyword in VIOLENT_KEYWORDS
    ):
        classifications.append(
            "Violent Offender"
        )

    if any(
        keyword in crime
        for crime in normalized
        for keyword in FINANCIAL_KEYWORDS
    ):
        classifications.append(
            "Financial/Cyber Offender"
        )

    if any(
        keyword in crime
        for crime in normalized
        for keyword in PROPERTY_KEYWORDS
    ):
        classifications.append(
            "Property Crime Offender"
        )

    if any(
        keyword in crime
        for crime in normalized
        for keyword in ORGANIZED_KEYWORDS
    ):
        classifications.append(
            "Organized Crime Indicator"
        )

    if total_cases >= 10:
        classifications.append(
            "Habitual Repeat Offender"
        )

    elif total_cases >= 3:
        classifications.append(
            "Repeat Offender"
        )

    if risk_score >= 80:
        classifications.append(
            "Critical Risk"
        )

    elif risk_score >= 60:
        classifications.append(
            "High Risk"
        )

    elif risk_score >= 30:
        classifications.append(
            "Medium Risk"
        )

    else:
        classifications.append(
            "Low Risk"
        )

    if not classifications:
        classifications.append(
            "Insufficient Behavioral Evidence"
        )

    return list(
        dict.fromkeys(
            classifications
        )
    )


def calculate_profile_score(
    total_cases: int,
    unique_crime_types: int,
    arrest_count: int,
    conviction_count: int,
    existing_risk_score: float,
) -> float:
    score = 0.0

    score += min(
        total_cases * 4,
        35,
    )

    score += min(
        unique_crime_types * 5,
        20,
    )

    score += min(
        arrest_count * 3,
        15,
    )

    score += min(
        conviction_count * 5,
        20,
    )

    score += min(
        float(existing_risk_score) * 0.1,
        10,
    )

    return round(
        min(score, 100.0),
        2,
    )


def determine_reoffending_risk(
    profile_score: float,
) -> str:
    if profile_score >= 80:
        return "Critical"

    if profile_score >= 60:
        return "High"

    if profile_score >= 35:
        return "Medium"

    return "Low"


def build_behavioral_profile(
    db: Session,
    criminal_id: str,
) -> dict | None:
    records = (
        db.query(CriminalHistory)
        .filter(
            func.lower(
                CriminalHistory.criminal_id
            )
            == criminal_id.strip().lower()
        )
        .all()
    )

    if not records:
        return None

    first = records[0]

    crime_types = [
        record.crime_type
        for record in records
        if record.crime_type
    ]

    crime_frequency = Counter(
        crime_types
    )

    total_cases = len(records)

    arrest_count = sum(
        1
        for record in records
        if str(
            getattr(
                record,
                "arrest_status",
                "",
            )
        ).lower()
        in {
            "arrested",
            "in custody",
            "convicted",
        }
    )

    conviction_count = sum(
        1
        for record in records
        if "convict"
        in str(
            getattr(
                record,
                "arrest_status",
                "",
            )
        ).lower()
    )

    existing_risk_scores = [
        float(
            getattr(
                record,
                "risk_score",
                0,
            )
            or 0
        )
        for record in records
    ]

    existing_risk_score = max(
        existing_risk_scores,
        default=0,
    )

    profile_score = calculate_profile_score(
        total_cases=total_cases,
        unique_crime_types=len(
            set(crime_types)
        ),
        arrest_count=arrest_count,
        conviction_count=conviction_count,
        existing_risk_score=existing_risk_score,
    )

    classifications = classify_behavior(
        crime_types=crime_types,
        total_cases=total_cases,
        risk_score=profile_score,
    )

    dominant_crime_type = (
        crime_frequency.most_common(1)[0][0]
        if crime_frequency
        else "Unknown"
    )

    return {
        "criminal_id": first.criminal_id,
        "criminal_name": first.criminal_name,
        "total_cases": total_cases,
        "unique_crime_types": len(
            set(crime_types)
        ),
        "dominant_crime_type": (
            dominant_crime_type
        ),
        "crime_frequency": dict(
            crime_frequency
        ),
        "arrest_count": arrest_count,
        "conviction_count": conviction_count,
        "profile_score": profile_score,
        "reoffending_risk": (
            determine_reoffending_risk(
                profile_score
            )
        ),
        "behavioral_classifications": (
            classifications
        ),
        "linked_firs": list(
            dict.fromkeys(
                record.fir_number
                for record in records
                if record.fir_number
            )
        ),
        "history": [
            serialize_record(record)
            for record in records
        ],
    }