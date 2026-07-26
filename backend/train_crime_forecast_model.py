from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


DATA_FILE = Path(
    "data/ncrb/master_crime_analytics.csv"
)

MODEL_DIR = Path(
    "models/crime_forecast"
)

MODEL_FILE = (
    MODEL_DIR / "ncrb_crime_forecast_pipeline.pkl"
)

METRICS_FILE = (
    MODEL_DIR / "training_metrics.txt"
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

TARGET_COLUMN = "total_ipc_crimes"


def main() -> None:
    print(
        "Loading real NCRB master dataset..."
    )

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Master dataset not found: "
            f"{DATA_FILE.resolve()}"
        )

    dataframe = pd.read_csv(
        DATA_FILE,
        low_memory=False,
        encoding_errors="ignore",
    )

    required_columns = set(
        FEATURE_COLUMNS
        + [TARGET_COLUMN]
    )

    missing_columns = (
        required_columns
        - set(dataframe.columns)
    )

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(
                sorted(missing_columns)
            )
        )

    working = dataframe[
        FEATURE_COLUMNS
        + [TARGET_COLUMN]
    ].copy()

    working["state"] = (
        working["state"]
        .astype(str)
        .str.strip()
    )

    working["district"] = (
        working["district"]
        .astype(str)
        .str.strip()
    )

    numeric_columns = [
        column
        for column in FEATURE_COLUMNS
        if column not in {
            "state",
            "district",
        }
    ] + [TARGET_COLUMN]

    for column in numeric_columns:
        working[column] = pd.to_numeric(
            working[column],
            errors="coerce",
        )

    working = working.dropna(
        subset=[
            "state",
            "district",
            "year",
            TARGET_COLUMN,
        ]
    )

    working = working[
        working[TARGET_COLUMN] >= 0
    ].copy()

    categorical_features = [
        "state",
        "district",
    ]

    numeric_features = [
        column
        for column in FEATURE_COLUMNS
        if column not in categorical_features
    ]

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                OneHotEncoder(
                    handle_unknown="ignore",
                    sparse_output=False,
                ),
                categorical_features,
            ),
            (
                "numeric",
                "passthrough",
                numeric_features,
            ),
        ],
        remainder="drop",
    )

    model = RandomForestRegressor(
        n_estimators=300,
        max_depth=20,
        min_samples_split=4,
        min_samples_leaf=2,
        random_state=52,
        n_jobs=-1,
    )

    pipeline = Pipeline(
        steps=[
            (
                "preprocessor",
                preprocessor,
            ),
            (
                "model",
                model,
            ),
        ]
    )

    features = working[
        FEATURE_COLUMNS
    ]

    target = working[
        TARGET_COLUMN
    ]

    (
        x_train,
        x_test,
        y_train,
        y_test,
    ) = train_test_split(
        features,
        target,
        test_size=0.2,
        random_state=52,
    )

    print(
        f"Training rows: {len(x_train):,}"
    )

    print(
        f"Testing rows: {len(x_test):,}"
    )

    print(
        "Training NCRB crime forecast model..."
    )

    pipeline.fit(
        x_train,
        y_train,
    )

    predictions = pipeline.predict(
        x_test
    )

    mae = mean_absolute_error(
        y_test,
        predictions,
    )

    r2 = r2_score(
        y_test,
        predictions,
    )

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    joblib.dump(
        pipeline,
        MODEL_FILE,
    )

    metrics_text = (
        "NCRB Crime Forecast Model\n"
        f"Rows: {len(working)}\n"
        f"Training rows: {len(x_train)}\n"
        f"Testing rows: {len(x_test)}\n"
        f"MAE: {mae:.4f}\n"
        f"R2: {r2:.4f}\n"
    )

    METRICS_FILE.write_text(
        metrics_text,
        encoding="utf-8",
    )

    print(
        "\nModel trained successfully."
    )

    print(
        f"MAE: {mae:.2f}"
    )

    print(
        f"R2 score: {r2:.4f}"
    )

    print(
        f"Model saved: "
        f"{MODEL_FILE.resolve()}"
    )

    print(
        f"Metrics saved: "
        f"{METRICS_FILE.resolve()}"
    )


if __name__ == "__main__":
    main()