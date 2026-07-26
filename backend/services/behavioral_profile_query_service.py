from __future__ import annotations

import re

from sqlalchemy.orm import Session

from backend.services.behavioral_profile_service import (
    build_behavioral_profile,
)


CRIMINAL_ID_PATTERN = re.compile(
    r"\bCR[-\s]?\d{1,6}\b",
    re.IGNORECASE,
)


def normalize_criminal_id(value: str) -> str:
    number_match = re.search(
        r"(\d+)$",
        value,
    )

    if not number_match:
        return value.upper().replace(" ", "-")

    return (
        f"CR-"
        f"{int(number_match.group(1)):05d}"
    )


def extract_criminal_id(
    question: str,
) -> str | None:
    match = CRIMINAL_ID_PATTERN.search(
        question
    )

    if match:
        return normalize_criminal_id(
            match.group(0)
        )

    numeric_match = re.search(
        r"\b(?:criminal id|offender id|criminal)"
        r"\s*[:#-]?\s*(\d{1,6})\b",
        question,
        re.IGNORECASE,
    )

    if numeric_match:
        return (
            f"CR-"
            f"{int(numeric_match.group(1)):05d}"
        )

    return None


def is_behavioral_profile_query(
    question: str,
) -> bool:
    normalized = question.lower()

    phrases = [
        "behavioral profile",
        "behavioural profile",
        "criminal profile",
        "offender profile",
        "reoffending risk",
        "repeat offender",
        "habitual offender",
        "crime behaviour",
        "crime behavior",
        "offender classification",
        "criminal classification",
        "risk profile",
        "is this offender violent",
        "is this criminal violent",
    ]

    return any(
        phrase in normalized
        for phrase in phrases
    )


def build_profile_answer(
    profile: dict,
) -> str:
    classifications = profile.get(
        "behavioral_classifications",
        [],
    )

    linked_firs = profile.get(
        "linked_firs",
        [],
    )

    crime_frequency = profile.get(
        "crime_frequency",
        {},
    )

    lines = [
        (
            "Behavioral Profile for "
            f"{profile['criminal_name']} "
            f"({profile['criminal_id']})"
        ),
        "",
        f"Total cases: {profile['total_cases']}",
        (
            "Unique crime types: "
            f"{profile['unique_crime_types']}"
        ),
        (
            "Dominant crime type: "
            f"{profile['dominant_crime_type']}"
        ),
        (
            "Behavioral profile score: "
            f"{profile['profile_score']}/100"
        ),
        (
            "Reoffending risk: "
            f"{profile['reoffending_risk']}"
        ),
        f"Arrest count: {profile['arrest_count']}",
        (
            "Conviction count: "
            f"{profile['conviction_count']}"
        ),
        "",
        "Behavioral classifications:",
    ]

    for classification in classifications:
        lines.append(
            f"- {classification}"
        )

    if crime_frequency:
        lines.extend(
            [
                "",
                "Crime pattern:",
            ]
        )

        for crime_type, count in sorted(
            crime_frequency.items(),
            key=lambda item: item[1],
            reverse=True,
        )[:5]:
            lines.append(
                f"- {crime_type}: {count} case(s)"
            )

    if linked_firs:
        lines.extend(
            [
                "",
                "Linked FIRs:",
            ]
        )

        for fir_number in linked_firs[:10]:
            lines.append(
                f"- {fir_number}"
            )

    lines.extend(
        [
            "",
            (
                "This profile is an analytical decision-support "
                "summary based on available records. It should "
                "not be treated as a definitive psychological "
                "diagnosis."
            ),
        ]
    )

    return "\n".join(lines)


def answer_behavioral_profile_query(
    db: Session,
    question: str,
) -> dict:
    criminal_id = extract_criminal_id(
        question
    )

    if not criminal_id:
        return {
            "answer": (
                "Please provide a criminal ID, for example "
                "CR-00001."
            ),
            "records_found": 0,
            "criminal_id": None,
            "data": [],
            "sources": [],
        }

    profile = build_behavioral_profile(
        db=db,
        criminal_id=criminal_id,
    )

    if profile is None:
        return {
            "answer": (
                f"No behavioral profile was found for "
                f"{criminal_id}."
            ),
            "records_found": 0,
            "criminal_id": criminal_id,
            "data": [],
            "sources": [],
        }

    return {
        "answer": build_profile_answer(
            profile
        ),
        "records_found": profile[
            "total_cases"
        ],
        "criminal_id": criminal_id,
        "data": [profile],
        "sources": [],
    }