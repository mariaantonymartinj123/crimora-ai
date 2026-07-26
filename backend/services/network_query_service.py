from __future__ import annotations

import re

from sqlalchemy.orm import Session

from backend.services.network_analysis_service import (
    build_fir_network,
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


def is_network_query(
    question: str,
) -> bool:
    normalized = question.lower()

    phrases = [
        "show network",
        "criminal network",
        "relationship graph",
        "connection graph",
        "who is connected",
        "linked persons",
        "linked people",
        "hidden relationships",
        "case network",
        "network for fir",
        "connections for fir",
        "associates",
    ]

    return any(
        phrase in normalized
        for phrase in phrases
    )


def build_network_answer(
    result: dict,
) -> str:
    summary = result["summary"]
    fir_number = result["fir_number"]

    node_types = summary.get(
        "node_types",
        {},
    )

    lines = [
        f"Criminal Network Summary for FIR {fir_number}",
        "",
        f"Total nodes: {summary['total_nodes']}",
        f"Total relationships: {summary['total_edges']}",
        "",
        "Connected entities:",
        f"- Victims: {node_types.get('victim', 0)}",
        f"- Vehicles: {node_types.get('vehicle', 0)}",
        f"- Vehicle owners/persons: "
        f"{node_types.get('person', 0)}",
        f"- CCTV records: {node_types.get('cctv', 0)}",
        f"- Transactions: "
        f"{node_types.get('transaction', 0)}",
        f"- Bank accounts: "
        f"{node_types.get('bank_account', 0)}",
        f"- Phone numbers: "
        f"{node_types.get('phone', 0)}",
        "",
        "Risk indicators:",
        f"- Suspicious transactions: "
        f"{summary['suspicious_transactions']}",
        f"- Suspicious calls: "
        f"{summary['suspicious_calls']}",
    ]

    nodes = result.get(
        "nodes",
        [],
    )

    important_nodes = [
        node
        for node in nodes
        if node.get("type")
        in {
            "person",
            "vehicle",
            "phone",
            "bank_account",
        }
    ]

    if important_nodes:
        lines.extend(
            [
                "",
                "Important connected entities:",
            ]
        )

        for node in important_nodes[:10]:
            lines.append(
                f"- {node.get('label', 'Unknown')} "
                f"({node.get('type', 'unknown')})"
            )

    return "\n".join(lines)


def answer_network_query(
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

    result = build_fir_network(
        db=db,
        fir_number=fir_number,
    )

    if result["summary"]["total_nodes"] <= 1:
        return {
            "answer": (
                f"No linked network records were found "
                f"for FIR {fir_number}."
            ),
            "records_found": 0,
            "fir_number": fir_number,
            "data": [result],
            "sources": [],
        }

    return {
        "answer": build_network_answer(
            result
        ),
        "records_found": (
            result["summary"]["total_nodes"]
        ),
        "fir_number": fir_number,
        "data": [result],
        "sources": [],
    }