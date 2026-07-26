from __future__ import annotations

from pathlib import Path

import pandas as pd


DATASET_DIR = Path(
    r"C:\Users\prade\proj\ksp-crime-ai\datasets\kaggle\crime_in_india\crime"
)

INPUT_FILES = [
    DATASET_DIR
    / "01_District_wise_crimes_committed_IPC_2001_2012.csv",

    DATASET_DIR
    / "01_District_wise_crimes_committed_IPC_2013.csv",

    DATASET_DIR
    / "01_District_wise_crimes_committed_IPC_2014.csv",
]

OUTPUT_FILE = Path(
    "data/ncrb/master_crime_analytics.csv"
)


STANDARD_COLUMNS = {
    "state": [
        "STATE/UT",
        "States/UTs",
        "STATE",
        "State",
    ],
    "district": [
        "DISTRICT",
        "District",
    ],
    "year": [
        "YEAR",
        "Year",
    ],
    "murder": [
        "MURDER",
        "Murder",
    ],
    "rape": [
        "RAPE",
        "Rape",
    ],
    "robbery": [
        "ROBBERY",
        "Robbery",
    ],
    "burglary": [
        "BURGLARY",
        "Criminal Trespass/Burglary",
        "Criminal Trespass or Burglary",
    ],
    "theft": [
        "THEFT",
        "Theft",
    ],
    "auto_theft": [
        "AUTO THEFT",
        "Auto Theft",
    ],
    "riots": [
        "RIOTS",
        "Riots",
    ],
    "cheating": [
        "CHEATING",
        "Cheating",
    ],
    "arson": [
        "ARSON",
        "Arson",
    ],
    "dowry_deaths": [
        "DOWRY DEATHS",
        "Dowry Deaths",
    ],
    "causing_death_by_negligence": [
        "CAUSING DEATH BY NEGLIGENCE",
        "Causing Death by Negligence",
    ],
    "other_ipc_crimes": [
        "OTHER IPC CRIMES",
        "Other IPC crimes",
    ],
    "total_ipc_crimes": [
        "TOTAL IPC CRIMES",
        "Total Cognizable IPC crimes",
    ],
}


def find_column(
    dataframe: pd.DataFrame,
    candidates: list[str],
) -> str | None:
    normalized_columns = {
        str(column).strip().lower(): column
        for column in dataframe.columns
    }

    for candidate in candidates:
        match = normalized_columns.get(
            candidate.strip().lower()
        )

        if match is not None:
            return match

    return None


def clean_text(value) -> str:
    if pd.isna(value):
        return ""

    return str(value).strip()


def clean_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(
        series,
        errors="coerce",
    ).fillna(0)


def standardize_file(
    file_path: Path,
) -> pd.DataFrame:
    print(
        f"Reading: {file_path.name}"
    )

    dataframe = pd.read_csv(
        file_path,
        low_memory=False,
        encoding_errors="ignore",
    )

    output = pd.DataFrame()

    for standard_name, candidates in STANDARD_COLUMNS.items():
        source_column = find_column(
            dataframe,
            candidates,
        )

        if source_column is None:
            if standard_name in {
                "state",
                "district",
            }:
                output[standard_name] = ""

            elif standard_name == "year":
                output[standard_name] = 0

            else:
                output[standard_name] = 0

            print(
                f"  Missing column mapped as zero/blank: "
                f"{standard_name}"
            )

            continue

        output[standard_name] = dataframe[
            source_column
        ]

    output["state"] = (
        output["state"]
        .apply(clean_text)
        .str.upper()
    )

    output["district"] = (
        output["district"]
        .apply(clean_text)
        .str.upper()
    )

    output["year"] = clean_numeric(
        output["year"]
    ).astype(int)

    numeric_columns = [
        column
        for column in output.columns
        if column not in {
            "state",
            "district",
            "year",
        }
    ]

    for column in numeric_columns:
        output[column] = clean_numeric(
            output[column]
        ).astype(int)

    output = output[
        (
            output["state"] != ""
        )
        & (
            output["district"] != ""
        )
        & (
            output["year"] > 0
        )
    ].copy()

    output["source_file"] = (
        file_path.name
    )

    return output


def remove_summary_rows(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    summary_keywords = {
        "TOTAL",
        "TOTAL DISTRICT(S)",
        "ZZ TOTAL",
        "GRAND TOTAL",
        "STATE TOTAL",
    }

    return dataframe[
        ~dataframe["district"].isin(
            summary_keywords
        )
    ].copy()


def main() -> None:
    print(
        "Preparing NCRB master analytics dataset..."
    )

    missing_files = [
        file_path
        for file_path in INPUT_FILES
        if not file_path.exists()
    ]

    if missing_files:
        raise FileNotFoundError(
            "Missing NCRB file(s):\n"
            + "\n".join(
                str(file_path)
                for file_path in missing_files
            )
        )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    frames = [
        standardize_file(
            file_path
        )
        for file_path in INPUT_FILES
    ]

    master = pd.concat(
        frames,
        ignore_index=True,
    )

    master = remove_summary_rows(
        master
    )

    master = master.drop_duplicates(
        subset=[
            "state",
            "district",
            "year",
        ],
        keep="last",
    )

    master = master.sort_values(
        [
            "state",
            "district",
            "year",
        ]
    ).reset_index(
        drop=True
    )

    master["violent_crimes"] = (
        master["murder"]
        + master["rape"]
        + master["robbery"]
    )

    master["property_crimes"] = (
        master["burglary"]
        + master["theft"]
        + master["auto_theft"]
        + master["arson"]
    )

    master["crime_risk_index"] = (
        master["violent_crimes"] * 2
        + master["property_crimes"]
        + master["riots"]
        + master["cheating"]
    )

    master.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8",
    )

    print(
        "\nNCRB master dataset created successfully."
    )

    print(
        f"Rows: {len(master):,}"
    )

    print(
        f"States/UTs: "
        f"{master['state'].nunique():,}"
    )

    print(
        f"Districts: "
        f"{master['district'].nunique():,}"
    )

    print(
        f"Years: "
        f"{master['year'].min()}-"
        f"{master['year'].max()}"
    )

    print(
        f"Output: {OUTPUT_FILE.resolve()}"
    )

    print(
        "\nSample:"
    )

    print(
        master.head(10).to_string(
            index=False
        )
    )


if __name__ == "__main__":
    main()