from __future__ import annotations

import re

from backend.services.crime_forecast_service import (
    forecast_district_crime,
)


def is_crime_forecast_query(
    question: str,
) -> bool:
    normalized = question.lower()

    phrases = [
        "predict crime",
        "crime forecast",
        "forecast crime",
        "crime trend",
        "future crime",
        "next year crime",
        "predicted crime",
        "crime prediction",
        "district forecast",
        "crime increase",
        "crime decrease",
    ]

    return any(
        phrase in normalized
        for phrase in phrases
    )


def extract_target_year(
    question: str,
) -> int | None:
    matches = re.findall(
        r"\b(20\d{2}|21\d{2})\b",
        question,
    )

    if not matches:
        return None

    return int(matches[-1])


def extract_state_and_district(
    question: str,
) -> tuple[str | None, str | None]:
    normalized = question.strip()

    pattern = re.search(
        r"(?:in|for)\s+(.+?)(?:\s+for\s+\d{4}|\s+in\s+\d{4}|$)",
        normalized,
        re.IGNORECASE,
    )

    if not pattern:
        return None, None

    location_text = pattern.group(1).strip()

    if "," in location_text:
        district, state = [
            item.strip()
            for item in location_text.split(
                ",",
                maxsplit=1,
            )
        ]

        return state, district

    return None, location_text


def build_forecast_answer(
    result: dict,
) -> str:
    lines = [
        (
            f"Crime Forecast for "
            f"{result['district']}, "
            f"{result['state']}"
        ),
        "",
        (
            "Latest available NCRB year: "
            f"{result['latest_available_year']}"
        ),
        (
            "Forecast year: "
            f"{result['target_year']}"
        ),
        (
            "Latest total IPC crimes: "
            f"{result['latest_total_ipc_crimes']}"
        ),
        (
            "Predicted total IPC crimes: "
            f"{result['predicted_total_ipc_crimes']}"
        ),
        (
            "Predicted change: "
            f"{result['predicted_change']}"
        ),
        (
            "Percentage change: "
            f"{result['percentage_change']}%"
        ),
        (
            "Trend: "
            f"{result['trend']}"
        ),
        (
            "Risk level: "
            f"{result['risk_level']}"
        ),
        "",
        result["warning"],
    ]

    return "\n".join(lines)


def answer_crime_forecast_query(
    question: str,
) -> dict:
    target_year = extract_target_year(
        question
    )

    state, district = (
        extract_state_and_district(
            question
        )
    )

    if not district:
        return {
            "answer": (
                "Please provide a district, for example "
                "'Predict crime in Bangalore for 2015'."
            ),
            "records_found": 0,
            "data": [],
            "sources": [],
        }

    if not target_year:
        return {
            "answer": (
                "Please provide the forecast year, for example "
                "2015."
            ),
            "records_found": 0,
            "data": [],
            "sources": [],
        }

    if not state:
        return {
            "answer": (
                "Please provide both district and state, for example "
                "'Predict crime in Bangalore, Karnataka for 2015'."
            ),
            "records_found": 0,
            "data": [],
            "sources": [],
        }

    try:
        result = forecast_district_crime(
            state=state,
            district=district,
            target_year=target_year,
        )

    except ValueError as error:
        return {
            "answer": str(error),
            "records_found": 0,
            "data": [],
            "sources": [],
        }

    return {
        "answer": build_forecast_answer(
            result
        ),
        "records_found": len(
            result.get(
                "historical_records",
                [],
            )
        ),
        "data": [result],
        "sources": [],
        "state": result["state"],
        "district": result["district"],
        "target_year": result["target_year"],
    }