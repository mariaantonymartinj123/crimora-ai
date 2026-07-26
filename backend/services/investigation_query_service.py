from __future__ import annotations

import re

from sqlalchemy.orm import Session

from backend.services.investigation_service import (
    get_complete_investigation,
)


FIR_PATTERN = re.compile(
    r"\bIND[-\s]?CRIME[-\s]?\d{1,7}\b",
    re.IGNORECASE,
)


def normalize_fir_number(value: str) -> str:
    cleaned = (
        value.upper()
        .replace(" ", "-")
    )

    match = re.search(
        r"(\d+)$",
        cleaned,
    )

    if not match:
        return cleaned

    number = int(match.group(1))

    return f"IND-CRIME-{number:07d}"


def extract_fir_number(
    question: str,
) -> str | None:
    match = FIR_PATTERN.search(question)

    if match:
        return normalize_fir_number(
            match.group(0)
        )

    numeric_match = re.search(
        r"\b(?:fir|crime id|crime number|case id)"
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


def is_complete_investigation_query(
    question: str,
) -> bool:
    normalized = question.lower()

    investigation_phrases = [
        "complete investigation",
        "full investigation",
        "complete case",
        "full case",
        "everything related",
        "all details",
        "all evidence",
        "case intelligence",
        "investigation report",
        "complete fir",
        "full fir",
        "show everything",
        "give everything",
    ]

    return any(
        phrase in normalized
        for phrase in investigation_phrases
    )


def build_investigation_answer(
    result: dict,
) -> str:
    fir_number = result["fir_number"]
    summary = result["summary"]

    if result["records_found"] == 0:
        return (
            f"No linked investigation records were found "
            f"for FIR {fir_number}."
        )

    lines = [
        f"Complete Investigation Summary for FIR {fir_number}",
        "",
        f"Total linked records: {result['records_found']}",
        "",
        "Available intelligence:",
        f"- Victims: {summary['victims']}",
        f"- Investigation timeline events: "
        f"{summary['timeline_events']}",
        f"- Linked vehicles: {summary['vehicles']}",
        f"- CCTV evidence records: "
        f"{summary['cctv_records']}",
        f"- Financial transactions: "
        f"{summary['transactions']}",
        f"- Call-detail records: "
        f"{summary['call_records']}",
        "",
        "Risk indicators:",
        f"- Suspicious financial transactions: "
        f"{summary['suspicious_transactions']}",
        f"- Suspicious calls: "
        f"{summary['suspicious_calls']}",
        f"- Verified or matched CCTV evidence: "
        f"{summary['verified_cctv_evidence']}",
    ]

    vehicles = result.get(
        "vehicles",
        [],
    )

    if vehicles:
        lines.extend(
            [
                "",
                "Linked vehicles:",
            ]
        )

        for vehicle in vehicles[:3]:
            lines.append(
                "- "
                f"{vehicle.get('registration_number', 'Unknown')} | "
                f"{vehicle.get('manufacturer', '')} "
                f"{vehicle.get('model', '')} | "
                f"Status: "
                f"{vehicle.get('vehicle_status', 'Unknown')}"
            )

    cctv_records = result.get(
        "cctv",
        [],
    )

    if cctv_records:
        lines.extend(
            [
                "",
                "CCTV evidence:",
            ]
        )

        for record in cctv_records[:3]:
            lines.append(
                "- "
                f"{record.get('cctv_id', 'Unknown')} | "
                f"{record.get('detection_type', 'Unknown')} | "
                f"{record.get('camera_location', 'Unknown')} | "
                f"Status: "
                f"{record.get('evidence_status', 'Unknown')}"
            )

            footage_path = record.get(
                "footage_path"
            )

            if footage_path:
                lines.append(
                    f"  Footage: {footage_path}"
                )

    return "\n".join(lines)


def answer_complete_investigation_query(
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
            "data": [],
            "sources": [],
            "records_found": 0,
        }

    result = get_complete_investigation(
        db=db,
        fir_number=fir_number,
    )

    return {
        "answer": build_investigation_answer(
            result
        ),
        "data": [result],
        "sources": [],
        "records_found": result[
            "records_found"
        ],
        "fir_number": fir_number,
    }