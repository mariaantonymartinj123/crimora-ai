from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.linear_model import LinearRegression


DATASET_PATH = Path(
    "data/district_analytics/"
    "india_district_crime_2014_2023_30k.csv"
)


@lru_cache(maxsize=1)
def load_forecast_dataset() -> pd.DataFrame:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Forecast dataset not found: {DATASET_PATH}"
        )

    dataframe = pd.read_csv(
        DATASET_PATH,
        low_memory=False,
        encoding_errors="ignore",
    )

    required_columns = {
        "State",
        "District",
        "Year",
        "Crime_Type",
        "Cases_Reported",
        "Chargesheeted",
        "Convictions",
        "Population",
        "Crime_Rate_per_100k",
    }

    missing_columns = required_columns - set(dataframe.columns)

    if missing_columns:
        raise ValueError(
            "Forecast dataset is missing columns: "
            + ", ".join(sorted(missing_columns))
        )

    numeric_columns = [
        "Year",
        "Cases_Reported",
        "Chargesheeted",
        "Convictions",
        "Population",
        "Crime_Rate_per_100k",
    ]

    for column in numeric_columns:
        dataframe[column] = pd.to_numeric(
            dataframe[column],
            errors="coerce",
        )

    dataframe = dataframe.dropna(
        subset=[
            "State",
            "District",
            "Year",
            "Cases_Reported",
        ]
    )

    dataframe["Year"] = dataframe["Year"].astype(int)

    return dataframe


def calculate_risk_level(score: float) -> str:
    if score >= 70:
        return "High"

    if score >= 40:
        return "Medium"

    return "Low"


def forecast_series(
    years: list[int],
    values: list[float],
    next_year: int,
) -> float:
    if not years or not values:
        return 0.0

    if len(set(years)) < 2:
        return max(float(values[-1]), 0.0)

    model = LinearRegression()

    features = pd.DataFrame(
        {
            "year": years,
        }
    )

    model.fit(features, values)

    prediction = model.predict(
        pd.DataFrame(
            {
                "year": [next_year],
            }
        )
    )[0]

    return max(float(prediction), 0.0)


def build_forecast_summary(
    state: str | None = None,
    crime_type: str | None = None,
    limit: int = 15,
) -> dict[str, Any]:
    dataframe = load_forecast_dataset().copy()

    if state:
        dataframe = dataframe[
            dataframe["State"].str.lower()
            == state.strip().lower()
        ]

    if crime_type:
        dataframe = dataframe[
            dataframe["Crime_Type"].str.lower()
            == crime_type.strip().lower()
        ]

    if dataframe.empty:
        return {
            "filters": {
                "state": state,
                "crime_type": crime_type,
            },
            "summary": {
                "records": 0,
                "latest_year": None,
                "forecast_year": None,
                "total_reported": 0,
                "average_crime_rate": 0,
            },
            "district_forecasts": [],
            "historical_trend": [],
            "crime_types": [],
            "states": [],
        }

    latest_year = int(dataframe["Year"].max())
    forecast_year = latest_year + 1

    latest_data = dataframe[
        dataframe["Year"] == latest_year
    ]

    district_forecasts = []

    grouped = dataframe.groupby(
        ["State", "District"],
        dropna=False,
    )

    for (group_state, district), group in grouped:
        yearly = (
            group.groupby("Year", as_index=False)
            .agg(
                {
                    "Cases_Reported": "sum",
                    "Chargesheeted": "sum",
                    "Convictions": "sum",
                    "Population": "max",
                    "Crime_Rate_per_100k": "mean",
                }
            )
            .sort_values("Year")
        )

        years = yearly["Year"].astype(int).tolist()

        reported_values = (
            yearly["Cases_Reported"]
            .astype(float)
            .tolist()
        )

        predicted_cases = forecast_series(
            years=years,
            values=reported_values,
            next_year=forecast_year,
        )

        latest_row = yearly.iloc[-1]

        latest_cases = float(
            latest_row["Cases_Reported"]
        )

        crime_rate = float(
            latest_row["Crime_Rate_per_100k"]
        )

        chargesheeted = float(
            latest_row["Chargesheeted"]
        )

        convictions = float(
            latest_row["Convictions"]
        )

        growth_percentage = 0.0

        if latest_cases > 0:
            growth_percentage = (
                (predicted_cases - latest_cases)
                / latest_cases
            ) * 100

        chargesheet_rate = (
            chargesheeted / latest_cases * 100
            if latest_cases > 0
            else 0
        )

        conviction_rate = (
            convictions / latest_cases * 100
            if latest_cases > 0
            else 0
        )

        district_forecasts.append(
            {
                "state": str(group_state),
                "district": str(district),
                "latest_year": int(yearly.iloc[-1]["Year"]),
                "latest_cases": round(latest_cases),
                "forecast_year": forecast_year,
                "predicted_cases": round(predicted_cases),
                "expected_growth_percentage": round(
                    growth_percentage,
                    2,
                ),
                "crime_rate_per_100k": round(
                    crime_rate,
                    2,
                ),
                "chargesheet_rate": round(
                    chargesheet_rate,
                    2,
                ),
                "conviction_rate": round(
                    conviction_rate,
                    2,
                ),
            }
        )

    if district_forecasts:
        max_predicted = max(
            item["predicted_cases"]
            for item in district_forecasts
        )

        max_rate = max(
            item["crime_rate_per_100k"]
            for item in district_forecasts
        )

        max_growth = max(
            max(item["expected_growth_percentage"], 0)
            for item in district_forecasts
        )

        for item in district_forecasts:
            predicted_component = (
                item["predicted_cases"] / max_predicted * 45
                if max_predicted
                else 0
            )

            rate_component = (
                item["crime_rate_per_100k"] / max_rate * 35
                if max_rate
                else 0
            )

            growth_component = (
                max(
                    item["expected_growth_percentage"],
                    0,
                )
                / max_growth
                * 20
                if max_growth
                else 0
            )

            risk_score = (
                predicted_component
                + rate_component
                + growth_component
            )

            item["risk_score"] = round(risk_score, 2)
            item["risk_level"] = calculate_risk_level(
                risk_score
            )

    district_forecasts.sort(
        key=lambda item: item["risk_score"],
        reverse=True,
    )

    historical = (
        dataframe.groupby("Year", as_index=False)
        .agg(
            {
                "Cases_Reported": "sum",
                "Chargesheeted": "sum",
                "Convictions": "sum",
            }
        )
        .sort_values("Year")
    )

    historical_trend = [
        {
            "year": int(row["Year"]),
            "cases_reported": int(row["Cases_Reported"]),
            "chargesheeted": int(row["Chargesheeted"]),
            "convictions": int(row["Convictions"]),
        }
        for _, row in historical.iterrows()
    ]

    top_crime_types = (
        latest_data.groupby(
            "Crime_Type",
            as_index=False,
        )["Cases_Reported"]
        .sum()
        .sort_values(
            "Cases_Reported",
            ascending=False,
        )
        .head(10)
    )

    return {
        "filters": {
            "state": state,
            "crime_type": crime_type,
        },
        "summary": {
            "records": int(len(dataframe)),
            "latest_year": latest_year,
            "forecast_year": forecast_year,
            "total_reported": int(
                latest_data["Cases_Reported"].sum()
            ),
            "average_crime_rate": round(
                float(
                    latest_data[
                        "Crime_Rate_per_100k"
                    ].mean()
                ),
                2,
            ),
            "high_risk_districts": sum(
                1
                for item in district_forecasts
                if item["risk_level"] == "High"
            ),
        },
        "district_forecasts": district_forecasts[:limit],
        "historical_trend": historical_trend,
        "crime_types": [
            {
                "crime_type": str(row["Crime_Type"]),
                "cases_reported": int(
                    row["Cases_Reported"]
                ),
            }
            for _, row in top_crime_types.iterrows()
        ],
        "states": sorted(
            dataframe["State"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        ),
    }


def get_available_filters() -> dict[str, list[str]]:
    dataframe = load_forecast_dataset()

    return {
        "states": sorted(
            dataframe["State"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        ),
        "crime_types": sorted(
            dataframe["Crime_Type"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        ),
    }