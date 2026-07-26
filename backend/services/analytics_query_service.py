import re
from dataclasses import dataclass
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models.crime import Crime
from backend.services.crime_search import (
    apply_known_corrections,
    fuzzy_extract_value,
    get_database_values,
)


@dataclass
class AnalyticsAnswer:
    handled: bool
    answer: str = ""
    corrected_question: str = ""
    records_found: int = 0


ANALYTICS_TERMS = {
    "how many",
    "count",
    "number of",
    "total",
    "average",
    "mean",
    "percentage",
    "percent",
    "highest",
    "lowest",
    "most",
    "least",
    "top",
    "distribution",
}


AGE_COMPARISON_TERMS = {
    "under",
    "below",
    "less than",
    "younger than",
    "over",
    "above",
    "greater than",
    "older than",
    "aged",
    "age is",
    "age equals",
}


def get_active_question(question: str) -> str:
    normalized = question.lower().strip()

    marker = "current follow-up requirement:"

    if marker in normalized:
        return normalized.split(marker, 1)[1].strip()

    return normalized


def contains_age_query(question: str) -> bool:
    normalized = question.lower()

    subject_present = any(
        word in normalized
        for word in {
            "victim",
            "victims",
            "accused",
            "offender",
            "offenders",
            "person",
            "persons",
        }
    )

    age_condition_present = any(
        term in normalized
        for term in AGE_COMPARISON_TERMS
    ) and bool(
        re.search(r"\b\d+\b", normalized)
    )

    return subject_present and age_condition_present


def is_analytics_question(question: str) -> bool:
    normalized = question.lower()

    if any(
        term in normalized
        for term in ANALYTICS_TERMS
    ):
        return True

    # Queries such as "victims under 15 years of age" must be
    # treated as full-database analytics even without "how many".
    if contains_age_query(normalized):
        return True

    return False


def extract_age_limit(
    question: str,
) -> tuple[Optional[str], Optional[int]]:
    """
    Returns the latest age condition.

    Examples:
    victims under 15 years of age -> ("under", 15)
    victims under the age of 15 -> ("under", 15)
    how many under 10 -> ("under", 10)
    victims aged 15 -> ("equal", 15)
    victims over 60 -> ("over", 60)
    """

    normalized = question.lower()

    matches: list[tuple[int, str, int]] = []

    patterns = [
        (
            "under",
            r"(?:under|below|less\s+than|younger\s+than)"
            r"\s+(?:the\s+)?(?:age\s+of\s+)?(\d+)",
        ),
        (
            "over",
            r"(?:over|above|greater\s+than|older\s+than)"
            r"\s+(?:the\s+)?(?:age\s+of\s+)?(\d+)",
        ),
        (
            "equal",
            r"\b(?:aged|age\s+is|age\s+equals)\s+(\d+)\b",
        ),
    ]

    for operation, pattern in patterns:
        for match in re.finditer(pattern, normalized):
            matches.append(
                (
                    match.start(),
                    operation,
                    int(match.group(1)),
                )
            )

    if not matches:
        return None, None

    matches.sort(key=lambda item: item[0])

    _, operation, age = matches[-1]

    return operation, age


def extract_top_limit(question: str) -> int:
    matches = list(
        re.finditer(
            r"\btop\s+(\d+)\b",
            question.lower(),
        )
    )

    if not matches:
        return 5

    return max(
        1,
        min(int(matches[-1].group(1)), 20),
    )


def build_filters(
    db: Session,
    corrected_question: str,
):
    filters = []

    crime_types = get_database_values(
        db,
        Crime.crime_type,
    )

    districts = get_database_values(
        db,
        Crime.district,
    )

    crime_type = fuzzy_extract_value(
        corrected_question,
        crime_types,
        score_cutoff=82,
    )

    district = fuzzy_extract_value(
        corrected_question,
        districts,
        score_cutoff=82,
    )

    normalized = corrected_question.lower()
    active_question = get_active_question(
        corrected_question
    )

    status = None

    if any(
        phrase in active_question
        for phrase in {
            "closed",
            "solved",
            "completed",
        }
    ):
        status = "Closed"

    elif any(
        phrase in active_question
        for phrase in {
            "open",
            "pending",
            "under investigation",
            "investigating",
        }
    ):
        status = "Under Investigation"

    elif "closed" in normalized:
        status = "Closed"

    elif any(
        phrase in normalized
        for phrase in {
            "open",
            "pending",
            "under investigation",
        }
    ):
        status = "Under Investigation"

    if crime_type:
        filters.append(
            Crime.crime_type.ilike(
                f"%{crime_type}%"
            )
        )

    if district:
        filters.append(
            Crime.district.ilike(
                f"%{district}%"
            )
        )

    if status:
        filters.append(
            Crime.investigation_status == status
        )

    return filters, crime_type, district, status


def describe_filters(
    crime_type: Optional[str],
    district: Optional[str],
    status: Optional[str],
) -> str:
    parts = []

    if crime_type:
        parts.append(
            f"crime type {crime_type}"
        )

    if district:
        parts.append(
            f"district {district}"
        )

    if status:
        parts.append(
            f"status {status}"
        )

    if not parts:
        return "all available crime records"

    return ", ".join(parts)


def answer_count_query(
    db: Session,
    corrected_question: str,
) -> AnalyticsAnswer:
    filters, crime_type, district, status = build_filters(
        db,
        corrected_question,
    )

    query = db.query(Crime)

    if filters:
        query = query.filter(*filters)

    normalized = corrected_question.lower()

    operation, age = extract_age_limit(
        corrected_question
    )

    if (
        "victim" in normalized
        and age is not None
    ):
        query = query.filter(
            Crime.victim_age.isnot(None)
        )

        if operation == "under":
            query = query.filter(
                Crime.victim_age < age
            )

            condition = (
                f"under {age} years of age"
            )

        elif operation == "over":
            query = query.filter(
                Crime.victim_age > age
            )

            condition = (
                f"over {age} years of age"
            )

        else:
            query = query.filter(
                Crime.victim_age == age
            )

            condition = (
                f"aged {age}"
            )

        count = query.count()

        return AnalyticsAnswer(
            handled=True,
            corrected_question=corrected_question,
            records_found=count,
            answer=(
                f"I found {count:,} crime record(s) involving "
                f"victims {condition}.\n\n"
                f"Filters applied: "
                f"{describe_filters(crime_type, district, status)}."
            ),
        )

    if (
        any(
            term in normalized
            for term in {
                "accused",
                "offender",
                "offenders",
            }
        )
        and age is not None
    ):
        query = query.filter(
            Crime.accused_age.isnot(None)
        )

        if operation == "under":
            query = query.filter(
                Crime.accused_age < age
            )
            condition = f"under {age} years of age"

        elif operation == "over":
            query = query.filter(
                Crime.accused_age > age
            )
            condition = f"over {age} years of age"

        else:
            query = query.filter(
                Crime.accused_age == age
            )
            condition = f"aged {age}"

        count = query.count()

        return AnalyticsAnswer(
            handled=True,
            corrected_question=corrected_question,
            records_found=count,
            answer=(
                f"I found {count:,} crime record(s) involving "
                f"accused persons {condition}.\n\n"
                f"Filters applied: "
                f"{describe_filters(crime_type, district, status)}."
            ),
        )

    count = query.count()

    return AnalyticsAnswer(
        handled=True,
        corrected_question=corrected_question,
        records_found=count,
        answer=(
            f"I found {count:,} matching crime record(s).\n\n"
            f"Filters applied: "
            f"{describe_filters(crime_type, district, status)}."
        ),
    )


def answer_average_query(
    db: Session,
    corrected_question: str,
) -> AnalyticsAnswer:
    normalized = corrected_question.lower()

    filters, crime_type, district, status = build_filters(
        db,
        corrected_question,
    )

    if "victim" in normalized:
        age_column = Crime.victim_age
        subject = "victim"

    elif any(
        term in normalized
        for term in {
            "accused",
            "offender",
        }
    ):
        age_column = Crime.accused_age
        subject = "accused-person"

    else:
        return AnalyticsAnswer(
            handled=False
        )

    query = db.query(
        func.avg(age_column),
        func.count(Crime.id),
    ).filter(
        age_column.isnot(None)
    )

    if filters:
        query = query.filter(*filters)

    average_age, record_count = query.one()

    if average_age is None:
        return AnalyticsAnswer(
            handled=True,
            corrected_question=corrected_question,
            answer=(
                f"{subject.capitalize()} age information is not "
                "available for the selected records."
            ),
            records_found=0,
        )

    return AnalyticsAnswer(
        handled=True,
        corrected_question=corrected_question,
        records_found=int(record_count),
        answer=(
            f"The average {subject} age is "
            f"{float(average_age):.2f} years, calculated from "
            f"{int(record_count):,} record(s).\n\n"
            f"Filters applied: "
            f"{describe_filters(crime_type, district, status)}."
        ),
    )


def answer_percentage_query(
    db: Session,
    corrected_question: str,
) -> AnalyticsAnswer:
    normalized = corrected_question.lower()
    active_question = get_active_question(
        corrected_question
    )

    _, crime_type, district, _ = build_filters(
        db,
        corrected_question,
    )

    base_query = db.query(Crime)

    if crime_type:
        base_query = base_query.filter(
            Crime.crime_type.ilike(
                f"%{crime_type}%"
            )
        )

    if district:
        base_query = base_query.filter(
            Crime.district.ilike(
                f"%{district}%"
            )
        )

    total = base_query.count()

    if total == 0:
        return AnalyticsAnswer(
            handled=True,
            corrected_question=corrected_question,
            answer="No matching crime records are available.",
        )

    if "closed" in active_question:
        selected_status = "Closed"
        label = "closed"

    elif any(
        phrase in active_question
        for phrase in {
            "open",
            "under investigation",
            "pending",
        }
    ):
        selected_status = "Under Investigation"
        label = "under investigation"

    elif "closed" in normalized:
        selected_status = "Closed"
        label = "closed"

    elif any(
        phrase in normalized
        for phrase in {
            "open",
            "under investigation",
            "pending",
        }
    ):
        selected_status = "Under Investigation"
        label = "under investigation"

    else:
        return AnalyticsAnswer(
            handled=False
        )

    selected = (
        base_query
        .filter(
            Crime.investigation_status
            == selected_status
        )
        .count()
    )

    percentage = (
        selected / total
    ) * 100

    return AnalyticsAnswer(
        handled=True,
        corrected_question=corrected_question,
        records_found=selected,
        answer=(
            f"{selected:,} of {total:,} matching crime records "
            f"are {label}.\n\n"
            f"This represents {percentage:.2f}% "
            f"of the selected records."
        ),
    )


def answer_top_query(
    db: Session,
    corrected_question: str,
) -> AnalyticsAnswer:
    normalized = corrected_question.lower()

    limit = extract_top_limit(
        corrected_question
    )

    _, crime_type, district, status = build_filters(
        db,
        corrected_question,
    )

    if any(
        word in normalized
        for word in {
            "district",
            "districts",
            "city",
            "cities",
            "location",
            "locations",
        }
    ):
        query = (
            db.query(
                Crime.district,
                func.count(Crime.id).label("count"),
            )
            .filter(
                Crime.district.isnot(None)
            )
        )

        if crime_type:
            query = query.filter(
                Crime.crime_type.ilike(
                    f"%{crime_type}%"
                )
            )

        if status:
            query = query.filter(
                Crime.investigation_status == status
            )

        rows = (
            query
            .group_by(Crime.district)
            .order_by(
                func.count(Crime.id).desc()
            )
            .limit(limit)
            .all()
        )

        if not rows:
            return AnalyticsAnswer(
                handled=True,
                corrected_question=corrected_question,
                answer=(
                    "No matching district statistics were found."
                ),
            )

        lines = [
            f"Top {len(rows)} districts by matching crime records:",
            "",
        ]

        for index, row in enumerate(
            rows,
            start=1,
        ):
            lines.append(
                f"{index}. {row[0]} — {row[1]:,} cases"
            )

        if crime_type:
            lines.extend(
                [
                    "",
                    f"Crime type filter: {crime_type}",
                ]
            )

        if status:
            lines.append(
                f"Investigation-status filter: {status}"
            )

        return AnalyticsAnswer(
            handled=True,
            corrected_question=corrected_question,
            records_found=sum(
                row[1]
                for row in rows
            ),
            answer="\n".join(lines),
        )

    if any(
        phrase in normalized
        for phrase in {
            "crime type",
            "crime types",
            "crimes",
            "offence",
            "offences",
        }
    ):
        query = (
            db.query(
                Crime.crime_type,
                func.count(Crime.id).label("count"),
            )
            .filter(
                Crime.crime_type.isnot(None)
            )
        )

        if district:
            query = query.filter(
                Crime.district.ilike(
                    f"%{district}%"
                )
            )

        if status:
            query = query.filter(
                Crime.investigation_status == status
            )

        rows = (
            query
            .group_by(Crime.crime_type)
            .order_by(
                func.count(Crime.id).desc()
            )
            .limit(limit)
            .all()
        )

        if not rows:
            return AnalyticsAnswer(
                handled=True,
                corrected_question=corrected_question,
                answer=(
                    "No matching crime-type statistics were found."
                ),
            )

        lines = [
            f"Top {len(rows)} crime types:",
            "",
        ]

        for index, row in enumerate(
            rows,
            start=1,
        ):
            lines.append(
                f"{index}. {row[0]} — {row[1]:,} cases"
            )

        return AnalyticsAnswer(
            handled=True,
            corrected_question=corrected_question,
            records_found=sum(
                row[1]
                for row in rows
            ),
            answer="\n".join(lines),
        )

    return AnalyticsAnswer(
        handled=False
    )


def process_analytics_question(
    db: Session,
    question: str,
) -> AnalyticsAnswer:
    corrected_question = apply_known_corrections(
        question
    )

    if not is_analytics_question(
        corrected_question
    ):
        return AnalyticsAnswer(
            handled=False,
            corrected_question=corrected_question,
        )

    active_question = get_active_question(
        corrected_question
    )

    if any(
        word in active_question
        for word in {
            "percentage",
            "percent",
        }
    ):
        result = answer_percentage_query(
            db,
            corrected_question,
        )

        if result.handled:
            return result

    if any(
        word in active_question
        for word in {
            "average",
            "mean",
        }
    ):
        result = answer_average_query(
            db,
            corrected_question,
        )

        if result.handled:
            return result

    if any(
        word in active_question
        for word in {
            "top",
            "highest",
            "most",
        }
    ):
        result = answer_top_query(
            db,
            corrected_question,
        )

        if result.handled:
            return result

    return answer_count_query(
        db,
        corrected_question,
    )