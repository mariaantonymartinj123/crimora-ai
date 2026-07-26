from __future__ import annotations

import re
from typing import Any

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from backend.models.criminal_history import CriminalHistory


CRIMINAL_HISTORY_KEYWORDS = (
    "criminal history",
    "crime history",
    "history of",
    "repeat offender",
    "repeat offenders",
    "offender history",
    "criminal record",
    "criminal records",
    "cases against",
    "fir linked",
    "firs linked",
    "linked fir",
    "linked firs",
    "wanted criminal",
    "wanted criminals",
    "wanted offender",
    "wanted offenders",
    "absconding",
    "risk score",
    "risk level",
    "critical risk",
    "high risk offender",
    "high risk offenders",
    "how many cases",
    "criminal id",
)


def is_criminal_history_query(question: str) -> bool:
    """
    Detect whether the user is asking about offender or criminal-history data.
    """

    normalized = question.lower().strip()

    if any(
        keyword in normalized
        for keyword in CRIMINAL_HISTORY_KEYWORDS
    ):
        return True

    # Detect criminal IDs such as CR-00001.
    if re.search(
        r"\bCR[-\s]?\d{1,6}\b",
        question,
        flags=re.IGNORECASE,
    ):
        return True

    return False


def normalize_criminal_id(value: str) -> str:
    """
    Convert values such as CR00001 or CR 00001 into CR-00001.
    """

    match = re.search(
        r"\bCR[-\s]?(\d{1,6})\b",
        value,
        flags=re.IGNORECASE,
    )

    if not match:
        return value.strip().upper()

    number = int(match.group(1))

    return f"CR-{number:05d}"


def extract_criminal_id(question: str) -> str | None:
    match = re.search(
        r"\bCR[-\s]?\d{1,6}\b",
        question,
        flags=re.IGNORECASE,
    )

    if not match:
        return None

    return normalize_criminal_id(
        match.group(0)
    )


def extract_fir_number(question: str) -> str | None:
    match = re.search(
        r"\bIND-CRIME-\d{5,8}\b",
        question,
        flags=re.IGNORECASE,
    )

    if not match:
        return None

    return match.group(0).upper()


def extract_risk_level(question: str) -> str | None:
    normalized = question.lower()

    levels = {
        "critical": "Critical",
        "high risk": "High",
        "medium risk": "Medium",
        "low risk": "Low",
    }

    for phrase, level in levels.items():
        if phrase in normalized:
            return level

    return None


def extract_district(question: str) -> str | None:
    """
    Extract a district from phrases such as:
    'repeat offenders in Kanpur'
    """

    patterns = [
        r"\bin\s+([A-Za-z][A-Za-z\s]{1,40})$",
        r"\bfrom\s+([A-Za-z][A-Za-z\s]{1,40})$",
        r"\bdistrict\s+([A-Za-z][A-Za-z\s]{1,40})$",
    ]

    for pattern in patterns:
        match = re.search(
            pattern,
            question.strip(),
            flags=re.IGNORECASE,
        )

        if match:
            district = match.group(1).strip()

            district = re.sub(
                r"\b(?:district|city)$",
                "",
                district,
                flags=re.IGNORECASE,
            ).strip()

            if district:
                return district

    return None


def extract_person_name(question: str) -> str | None:
    """
    Extract a likely person's name from common criminal-history questions.
    """

    patterns = [
        r"criminal history (?:of|for)\s+(.+)",
        r"crime history (?:of|for)\s+(.+)",
        r"history of\s+(.+)",
        r"cases against\s+(.+)",
        r"records? (?:of|for)\s+(.+)",
        r"firs? linked to\s+(.+)",
        r"who is\s+(.+)",
        r"how many cases (?:are there )?(?:against|for)\s+(.+)",
    ]

    for pattern in patterns:
        match = re.search(
            pattern,
            question.strip(),
            flags=re.IGNORECASE,
        )

        if not match:
            continue

        value = match.group(1).strip(" ?.,'\"")

        value = re.sub(
            r"\b(?:in|from)\s+[A-Za-z\s]+$",
            "",
            value,
            flags=re.IGNORECASE,
        ).strip()

        if re.fullmatch(
            r"CR[-\s]?\d{1,6}",
            value,
            flags=re.IGNORECASE,
        ):
            return None

        if value:
            return value

    return None


def serialize_record(
    row: CriminalHistory,
) -> dict[str, Any]:
    return {
        "criminal_id": row.criminal_id,
        "criminal_name": row.criminal_name,
        "age": row.age,
        "gender": row.gender,
        "home_district": row.home_district,
        "fir_number": row.fir_number,
        "crime_type": row.crime_type,
        "district": row.district,
        "incident_date": row.incident_date,
        "arrest_date": row.arrest_date,
        "arrest_status": row.arrest_status,
        "case_outcome": row.case_outcome,
        "modus_operandi": row.modus_operandi,
        "total_cases": row.total_cases,
        "convictions": row.convictions,
        "violent_cases": row.violent_cases,
        "serious_cases": row.serious_cases,
        "risk_score": row.risk_score,
        "risk_level": row.risk_level,
    }


def build_sources(
    records: list[CriminalHistory],
    maximum: int = 20,
) -> list[dict[str, Any]]:
    sources: list[dict[str, Any]] = []
    seen_firs: set[str] = set()

    for row in records:
        if not row.fir_number:
            continue

        if row.fir_number in seen_firs:
            continue

        seen_firs.add(row.fir_number)

        sources.append(
            {
                "fir_number": row.fir_number,
                "criminal_id": row.criminal_id,
                "criminal_name": row.criminal_name,
                "crime_type": row.crime_type,
                "district": row.district,
            }
        )

        if len(sources) >= maximum:
            break

    return sources


def get_records_by_criminal_id(
    db: Session,
    criminal_id: str,
) -> list[CriminalHistory]:
    return (
        db.query(CriminalHistory)
        .filter(
            func.lower(
                CriminalHistory.criminal_id
            )
            == criminal_id.lower()
        )
        .order_by(
            CriminalHistory.incident_date.desc()
        )
        .all()
    )


def get_records_by_name(
    db: Session,
    name: str,
) -> list[CriminalHistory]:
    return (
        db.query(CriminalHistory)
        .filter(
            CriminalHistory.criminal_name.ilike(
                f"%{name}%"
            )
        )
        .order_by(
            CriminalHistory.risk_score.desc(),
            CriminalHistory.incident_date.desc(),
        )
        .all()
    )


def get_records_by_fir(
    db: Session,
    fir_number: str,
) -> list[CriminalHistory]:
    return (
        db.query(CriminalHistory)
        .filter(
            func.lower(
                CriminalHistory.fir_number
            )
            == fir_number.lower()
        )
        .order_by(
            CriminalHistory.risk_score.desc()
        )
        .all()
    )


def format_offender_profile(
    records: list[CriminalHistory],
) -> str:
    first = records[0]

    unique_firs = list(
        dict.fromkeys(
            row.fir_number
            for row in records
            if row.fir_number
        )
    )

    latest_records = records[:10]

    lines = [
        "Criminal History",
        "",
        f"Name: {first.criminal_name}",
        f"Criminal ID: {first.criminal_id}",
        f"Age: {first.age if first.age is not None else 'Not available'}",
        f"Gender: {first.gender or 'Not available'}",
        f"Home district: {first.home_district or 'Not available'}",
        f"Total cases: {first.total_cases or len(unique_firs)}",
        f"Convictions: {first.convictions or 0}",
        f"Violent cases: {first.violent_cases or 0}",
        f"Serious cases: {first.serious_cases or 0}",
        f"Risk score: {first.risk_score if first.risk_score is not None else 'Not available'}",
        f"Risk level: {first.risk_level or 'Not available'}",
        "",
        "Linked FIRs:",
    ]

    for index, row in enumerate(
        latest_records,
        start=1,
    ):
        lines.extend(
            [
                "",
                f"{index}. FIR: {row.fir_number}",
                f"Crime: {row.crime_type or 'Not available'}",
                f"District: {row.district or 'Not available'}",
                f"Incident date: {row.incident_date or 'Not available'}",
                f"Arrest status: {row.arrest_status or 'Not available'}",
                f"Case outcome: {row.case_outcome or 'Not available'}",
                f"Modus operandi: {row.modus_operandi or 'Not available'}",
            ]
        )

    remaining = len(records) - len(latest_records)

    if remaining > 0:
        lines.extend(
            [
                "",
                f"{remaining} additional linked case records were found.",
            ]
        )

    return "\n".join(lines)


def answer_repeat_offenders(
    db: Session,
    question: str,
) -> dict[str, Any]:
    district = extract_district(
        question
    )

    query = db.query(
        CriminalHistory.criminal_id.label(
            "criminal_id"
        ),
        func.max(
            CriminalHistory.criminal_name
        ).label(
            "criminal_name"
        ),
        func.max(
            CriminalHistory.home_district
        ).label(
            "home_district"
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
    )

    if district:
        query = query.filter(
            or_(
                CriminalHistory.district.ilike(
                    f"%{district}%"
                ),
                CriminalHistory.home_district.ilike(
                    f"%{district}%"
                ),
            )
        )

    rows = (
        query
        .filter(
            CriminalHistory.total_cases > 1
        )
        .group_by(
            CriminalHistory.criminal_id
        )
        .order_by(
            func.max(
                CriminalHistory.total_cases
            ).desc(),
            func.max(
                CriminalHistory.risk_score
            ).desc(),
        )
        .limit(20)
        .all()
    )

    if not rows:
        location_text = (
            f" in {district}"
            if district
            else ""
        )

        return {
            "answer": (
                "No repeat offenders were found"
                f"{location_text}."
            ),
            "sources": [],
            "intent": "criminal_history",
        }

    heading = "Top repeat offenders"

    if district:
        heading += f" in {district}"

    lines = [
        heading,
        "",
    ]

    for index, row in enumerate(
        rows,
        start=1,
    ):
        lines.append(
            f"{index}. {row.criminal_name} "
            f"({row.criminal_id}) — "
            f"{row.total_cases} cases, "
            f"risk {row.risk_level} "
            f"({row.risk_score}/100)"
        )

    return {
        "answer": "\n".join(lines),
        "sources": [],
        "intent": "criminal_history",
        "data": [
            {
                "criminal_id": row.criminal_id,
                "criminal_name": row.criminal_name,
                "home_district": row.home_district,
                "total_cases": row.total_cases,
                "risk_score": row.risk_score,
                "risk_level": row.risk_level,
            }
            for row in rows
        ],
    }


def answer_wanted_offenders(
    db: Session,
    question: str,
) -> dict[str, Any]:
    district = extract_district(
        question
    )

    query = db.query(
        CriminalHistory
    ).filter(
        CriminalHistory.arrest_status.in_(
            [
                "Wanted",
                "Absconding",
            ]
        )
    )

    if district:
        query = query.filter(
            or_(
                CriminalHistory.district.ilike(
                    f"%{district}%"
                ),
                CriminalHistory.home_district.ilike(
                    f"%{district}%"
                ),
            )
        )

    records = (
        query
        .order_by(
            CriminalHistory.risk_score.desc()
        )
        .limit(30)
        .all()
    )

    unique_records: list[CriminalHistory] = []
    seen_ids: set[str] = set()

    for row in records:
        if row.criminal_id in seen_ids:
            continue

        seen_ids.add(
            row.criminal_id
        )
        unique_records.append(
            row
        )

        if len(unique_records) >= 15:
            break

    if not unique_records:
        return {
            "answer": "No wanted or absconding offenders were found.",
            "sources": [],
            "intent": "criminal_history",
        }

    lines = [
        "Wanted and Absconding Offenders",
        "",
    ]

    for index, row in enumerate(
        unique_records,
        start=1,
    ):
        lines.append(
            f"{index}. {row.criminal_name} "
            f"({row.criminal_id}) — "
            f"{row.arrest_status}, "
            f"{row.total_cases} cases, "
            f"risk {row.risk_level} "
            f"({row.risk_score}/100)"
        )

    return {
        "answer": "\n".join(lines),
        "sources": build_sources(
            unique_records
        ),
        "intent": "criminal_history",
    }


def answer_risk_query(
    db: Session,
    question: str,
) -> dict[str, Any]:
    risk_level = extract_risk_level(
        question
    )

    if not risk_level:
        risk_level = "Critical"

    records = (
        db.query(CriminalHistory)
        .filter(
            func.lower(
                CriminalHistory.risk_level
            )
            == risk_level.lower()
        )
        .order_by(
            CriminalHistory.risk_score.desc(),
            CriminalHistory.total_cases.desc(),
        )
        .limit(50)
        .all()
    )

    unique_records: list[CriminalHistory] = []
    seen_ids: set[str] = set()

    for row in records:
        if row.criminal_id in seen_ids:
            continue

        seen_ids.add(
            row.criminal_id
        )
        unique_records.append(
            row
        )

        if len(unique_records) >= 15:
            break

    if not unique_records:
        return {
            "answer": (
                f"No {risk_level.lower()}-risk "
                "offenders were found."
            ),
            "sources": [],
            "intent": "criminal_history",
        }

    lines = [
        f"{risk_level}-Risk Offenders",
        "",
    ]

    for index, row in enumerate(
        unique_records,
        start=1,
    ):
        lines.append(
            f"{index}. {row.criminal_name} "
            f"({row.criminal_id}) — "
            f"{row.total_cases} cases, "
            f"score {row.risk_score}/100, "
            f"status {row.arrest_status}"
        )

    return {
        "answer": "\n".join(lines),
        "sources": build_sources(
            unique_records
        ),
        "intent": "criminal_history",
    }


def answer_criminal_history_query(
    db: Session,
    question: str,
) -> dict[str, Any]:
    """
    Main entry point used by the chat router.
    """

    normalized = question.lower().strip()

    if (
        "repeat offender" in normalized
        or "repeat offenders" in normalized
    ):
        return answer_repeat_offenders(
            db=db,
            question=question,
        )

    if (
        "wanted" in normalized
        or "absconding" in normalized
    ):
        return answer_wanted_offenders(
            db=db,
            question=question,
        )

    if (
        "risk" in normalized
        and not extract_criminal_id(question)
        and not extract_person_name(question)
    ):
        return answer_risk_query(
            db=db,
            question=question,
        )

    criminal_id = extract_criminal_id(
        question
    )

    if criminal_id:
        records = get_records_by_criminal_id(
            db=db,
            criminal_id=criminal_id,
        )

        if not records:
            return {
                "answer": (
                    "No criminal-history record was found "
                    f"for {criminal_id}."
                ),
                "sources": [],
                "intent": "criminal_history",
            }

        return {
            "answer": format_offender_profile(
                records
            ),
            "sources": build_sources(
                records
            ),
            "intent": "criminal_history",
            "data": [
                serialize_record(row)
                for row in records
            ],
        }

    fir_number = extract_fir_number(
        question
    )

    if fir_number:
        records = get_records_by_fir(
            db=db,
            fir_number=fir_number,
        )

        if not records:
            return {
                "answer": (
                    "No offender history was found "
                    f"for FIR {fir_number}."
                ),
                "sources": [],
                "intent": "criminal_history",
            }

        if len(records) == 1:
            row = records[0]

            answer = "\n".join(
                [
                    f"Offender linked to FIR {fir_number}",
                    "",
                    f"Name: {row.criminal_name}",
                    f"Criminal ID: {row.criminal_id}",
                    f"Crime: {row.crime_type}",
                    f"District: {row.district}",
                    f"Arrest status: {row.arrest_status}",
                    f"Case outcome: {row.case_outcome}",
                    f"Total cases: {row.total_cases}",
                    f"Risk level: {row.risk_level}",
                    f"Risk score: {row.risk_score}/100",
                ]
            )

        else:
            lines = [
                f"Offenders linked to FIR {fir_number}",
                "",
            ]

            for index, row in enumerate(
                records,
                start=1,
            ):
                lines.append(
                    f"{index}. {row.criminal_name} "
                    f"({row.criminal_id}) — "
                    f"{row.arrest_status}, "
                    f"risk {row.risk_level}"
                )

            answer = "\n".join(lines)

        return {
            "answer": answer,
            "sources": build_sources(
                records
            ),
            "intent": "criminal_history",
            "data": [
                serialize_record(row)
                for row in records
            ],
        }

    person_name = extract_person_name(
        question
    )

    if person_name:
        records = get_records_by_name(
            db=db,
            name=person_name,
        )

        if not records:
            return {
                "answer": (
                    "No criminal-history record was found "
                    f"for {person_name}."
                ),
                "sources": [],
                "intent": "criminal_history",
            }

        # A partial name may match several different offenders.
        unique_ids = {
            row.criminal_id
            for row in records
        }

        if len(unique_ids) > 1:
            unique_people: list[CriminalHistory] = []
            seen_ids: set[str] = set()

            for row in records:
                if row.criminal_id in seen_ids:
                    continue

                seen_ids.add(
                    row.criminal_id
                )
                unique_people.append(
                    row
                )

                if len(unique_people) >= 15:
                    break

            lines = [
                f"Multiple offenders matched '{person_name}'",
                "",
            ]

            for index, row in enumerate(
                unique_people,
                start=1,
            ):
                lines.append(
                    f"{index}. {row.criminal_name} "
                    f"({row.criminal_id}) — "
                    f"{row.total_cases} cases, "
                    f"risk {row.risk_level}"
                )

            lines.extend(
                [
                    "",
                    "Ask using the criminal ID to view the complete history.",
                ]
            )

            return {
                "answer": "\n".join(lines),
                "sources": build_sources(
                    unique_people
                ),
                "intent": "criminal_history",
            }

        return {
            "answer": format_offender_profile(
                records
            ),
            "sources": build_sources(
                records
            ),
            "intent": "criminal_history",
            "data": [
                serialize_record(row)
                for row in records
            ],
        }

    return {
        "answer": (
            "Please provide an offender name, criminal ID, "
            "FIR number, risk level, or district."
        ),
        "sources": [],
        "intent": "criminal_history",
    }