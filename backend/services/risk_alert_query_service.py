from __future__ import annotations

import re

from sqlalchemy.orm import Session

from backend.services.risk_alert_service import (
    build_fir_risk_alert,
)


FIR_PATTERN = re.compile(
    r"\bIND[-\s]?CRIME[-\s]?\d{1,7}\b",
    re.IGNORECASE,
)


def extract_fir_number(
    question: str,
) -> str | None:
    match = FIR_PATTERN.search(question)

    if match:
        raw = (
            match.group(0)
            .upper()
            .replace(" ", "-")
        )

        number_match = re.search(
            r"(\d+)$",
            raw,
        )

        if number_match:
            return (
                f"IND-CRIME-"
                f"{int(number_match.group(1)):07d}"
            )

    numeric_match = re.search(
        r"\b(?:fir|crime id|case id)"
        r"\s*[:#-]?\s*(\d{1,7})\b",
        question,
        re.IGNORECASE,
    )

    if numeric_match:
        return (
            f"IND-CRIME-"
            f"{int(numeric_match.group(1)):07d}"
        )

    return None


def is_risk_alert_query(
    question: str,
) -> bool:
    normalized = question.lower()

    phrases = [
        "risk alert",
        "risk alerts",
        "risk score",
        "alert level",
        "preventive action",
        "preventive actions",
        "recommended action",
        "recommended actions",
        "case risk",
        "high risk case",
        "critical case",
        "threat level",
        "risk indicators",
        "preventive intelligence",
        "what should police do",
        "what action should be taken",
    ]

    return any(
        phrase in normalized
        for phrase in phrases
    )


def build_risk_alert_answer(
    result: dict,
) -> str:
    lines = [
        (
            f"Risk Alert for FIR "
            f"{result['fir_number']}"
        ),
        "",
        f"Risk score: {result['risk_score']}/100",
        f"Alert level: {result['alert_level']}",
        "",
        "Risk indicators:",
    ]

    for reason in result.get(
        "alert_reasons",
        [],
    ):
        lines.append(
            f"- {reason}"
        )

    lines.extend(
        [
            "",
            "Recommended preventive actions:",
        ]
    )

    for action in result.get(
        "recommended_actions",
        [],
    ):
        lines.append(
            f"- {action}"
        )

    indicators = result.get(
        "indicators",
        {},
    )

    lines.extend(
        [
            "",
            "Indicator counts:",
            (
                "- Suspicious calls: "
                f"{indicators.get('suspicious_calls', 0)}"
            ),
            (
                "- Suspicious transactions: "
                f"{indicators.get('suspicious_transactions', 0)}"
            ),
            (
                "- Critical transactions: "
                f"{indicators.get('critical_transactions', 0)}"
            ),
            (
                "- Verified CCTV records: "
                f"{indicators.get('verified_cctv_records', 0)}"
            ),
            (
                "- Number-plate detections: "
                f"{indicators.get('number_plate_detections', 0)}"
            ),
            (
                "- High-risk vehicles: "
                f"{indicators.get('high_risk_vehicles', 0)}"
            ),
            (
                "- Critical offenders: "
                f"{indicators.get('critical_offenders', 0)}"
            ),
            (
                "- Investigation pending: "
                f"{indicators.get('investigation_pending', False)}"
            ),
            "",
            (
                "This alert is a decision-support output based "
                "on linked records and should be verified by "
                "the investigating officer."
            ),
        ]
    )

    return "\n".join(lines)


def answer_risk_alert_query(
    db: Session,
    question: str,
) -> dict:
    fir_number = extract_fir_number(
        question
    )

    if not fir_number:
        return {
            "answer": (
                "Please provide an FIR number, for example "
                "IND-CRIME-0036241."
            ),
            "records_found": 0,
            "fir_number": None,
            "data": [],
            "sources": [],
        }

    result = build_fir_risk_alert(
        db=db,
        fir_number=fir_number,
    )

    indicators = result.get(
        "indicators",
        {},
    )

    records_found = sum(
        value
        for value in indicators.values()
        if isinstance(value, int)
        and not isinstance(value, bool)
    )

    if indicators.get(
        "investigation_pending",
        False,
    ):
        records_found += 1

    return {
        "answer": build_risk_alert_answer(
            result
        ),
        "records_found": records_found,
        "fir_number": fir_number,
        "data": [result],
        "sources": [],
    }