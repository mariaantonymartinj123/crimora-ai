from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd


DATA_FILE = Path(
    "data/ncrb/master_crime_analytics.csv"
)

MODEL_FILE = Path(
    "models/crime_forecast/"
    "ncrb_crime_forecast_pipeline.pkl"
)


FEATURE_COLUMNS = [
    "state",
    "district",
    "year",
    "murder",
    "rape",
    "robbery",
    "burglary",
    "theft",
    "auto_theft",
    "riots",
    "cheating",
    "arson",
    "violent_crimes",
    "property_crimes",
    "crime_risk_index",
]


def load_resources():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"NCRB master dataset not found: "
            f"{DATA_FILE.resolve()}"
        )

    if not MODEL_FILE.exists():
        raise FileNotFoundError(
            f"Forecast model not found: "
            f"{MODEL_FILE.resolve()}"
        )

    dataframe = pd.read_csv(
        DATA_FILE,
        low_memory=False,
        encoding_errors="ignore",
    )

    pipeline = joblib.load(
        MODEL_FILE
    )

    return dataframe, pipeline


def normalize_text(value: str) -> str:
    return value.strip().upper()


def get_available_districts(
    state: str | None = None,
) -> list[dict]:
    dataframe, _ = load_resources()

    working = dataframe.copy()

    if state:
        normalized_state = normalize_text(
            state
        )

        working = working[
            working["state"].astype(str).str.upper()
            == normalized_state
        ]

    records = (
        working[
            [
                "state",
                "district",
            ]
        ]
        .drop_duplicates()
        .sort_values(
            [
                "state",
                "district",
            ]
        )
    )

    return records.to_dict(
        orient="records"
    )


def get_district_history(
    state: str,
    district: str,
) -> pd.DataFrame:
    dataframe, _ = load_resources()

    normalized_state = normalize_text(
        state
    )

    normalized_district = normalize_text(
        district
    )

    history = dataframe[
        (
            dataframe["state"]
            .astype(str)
            .str.upper()
            == normalized_state
        )
        & (
            dataframe["district"]
            .astype(str)
            .str.upper()
            == normalized_district
        )
    ].copy()

    return history.sort_values(
        "year"
    )


def forecast_district_crime(
    state: str,
    district: str,
    target_year: int,
) -> dict:
    history = get_district_history(
        state=state,
        district=district,
    )

    if history.empty:
        raise ValueError(
            "No NCRB history found for the supplied "
            "state and district."
        )

    latest = history.iloc[-1]

    _, pipeline = load_resources()

    feature_row = pd.DataFrame(
        [
            {
                "state": latest["state"],
                "district": latest["district"],
                "year": target_year,
                "murder": latest["murder"],
                "rape": latest["rape"],
                "robbery": latest["robbery"],
                "burglary": latest["burglary"],
                "theft": latest["theft"],
                "auto_theft": latest["auto_theft"],
                "riots": latest["riots"],
                "cheating": latest["cheating"],
                "arson": latest["arson"],
                "violent_crimes": (
                    latest["violent_crimes"]
                ),
                "property_crimes": (
                    latest["property_crimes"]
                ),
                "crime_risk_index": (
                    latest["crime_risk_index"]
                ),
            }
        ],
        columns=FEATURE_COLUMNS,
    )

    prediction = float(
        pipeline.predict(
            feature_row
        )[0]
    )

    latest_total = float(
        latest["total_ipc_crimes"]
    )

    change = prediction - latest_total

    percentage_change = (
        (change / latest_total) * 100
        if latest_total > 0
        else 0.0
    )

    if percentage_change >= 10:
        trend = "Increasing"

    elif percentage_change <= -10:
        trend = "Decreasing"

    else:
        trend = "Stable"

    risk_index = float(
        latest["crime_risk_index"]
    )

    if risk_index >= 5000:
        risk_level = "Critical"

    elif risk_index >= 2500:
        risk_level = "High"

    elif risk_index >= 1000:
        risk_level = "Medium"

    else:
        risk_level = "Low"

    return {
        "state": str(
            latest["state"]
        ),
        "district": str(
            latest["district"]
        ),
        "latest_available_year": int(
            latest["year"]
        ),
        "target_year": target_year,
        "latest_total_ipc_crimes": round(
            latest_total,
            2,
        ),
        "predicted_total_ipc_crimes": round(
            max(prediction, 0),
            2,
        ),
        "predicted_change": round(
            change,
            2,
        ),
        "percentage_change": round(
            percentage_change,
            2,
        ),
        "trend": trend,
        "risk_level": risk_level,
        "crime_risk_index": round(
            risk_index,
            2,
        ),
        "historical_records": (
            history[
                [
                    "year",
                    "total_ipc_crimes",
                    "violent_crimes",
                    "property_crimes",
                    "crime_risk_index",
                ]
            ]
            .to_dict(
                orient="records"
            )
        ),
        "warning": (
            "This forecast is a statistical decision-support "
            "estimate based on historical NCRB district data. "
            "It is not a prediction of specific criminal events."
        ),
    }