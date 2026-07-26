from __future__ import annotations

from pathlib import Path

import pandas as pd


SOURCE_FILE = Path(
    "data/crime_dataset/crime_dataset_india.csv"
)

OUTPUT_FILE = Path(
    "data/golden_firs/golden_firs.csv"
)

TARGET_FIRS = 100
RANDOM_SEED = 52


def clean_text(
    value,
    default: str = "Unknown",
) -> str:
    if pd.isna(value):
        return default

    text = str(value).strip()
    return text or default


def normalize_fir(value) -> str:
    raw = clean_text(value, "")

    try:
        number = int(float(raw))
        return f"IND-CRIME-{number:07d}"

    except ValueError:
        return raw


def main() -> None:
    print("Creating golden demo FIR list...")

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Crime dataset not found: "
            f"{SOURCE_FILE.resolve()}"
        )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    crimes = pd.read_csv(
        SOURCE_FILE,
        low_memory=False,
        encoding_errors="ignore",
    )

    required_columns = {
        "Report Number",
        "City",
        "Crime Description",
    }

    missing = required_columns - set(
        crimes.columns
    )

    if missing:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(sorted(missing))
        )

    crimes = crimes.dropna(
        subset=[
            "Report Number",
            "City",
            "Crime Description",
        ]
    ).copy()

    crimes["fir_number"] = crimes[
        "Report Number"
    ].apply(normalize_fir)

    crimes = crimes.drop_duplicates(
        subset=["fir_number"]
    )

    sample_size = min(
        TARGET_FIRS,
        len(crimes),
    )

    selected = crimes.sample(
        n=sample_size,
        random_state=RANDOM_SEED,
    ).copy()

    output = pd.DataFrame(
        {
            "fir_number": selected[
                "fir_number"
            ],
            "district": selected[
                "City"
            ].apply(clean_text),
            "crime_type": selected[
                "Crime Description"
            ].apply(clean_text),
        }
    )

    output = output.sort_values(
        "fir_number"
    ).reset_index(drop=True)

    output.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8",
    )

    print(
        "\nGolden FIR list created successfully."
    )
    print(
        f"Total golden FIRs: {len(output):,}"
    )
    print(
        f"Output: {OUTPUT_FILE.resolve()}"
    )

    print(
        "\nUse these FIRs for all future "
        "linked dataset generation."
    )

    print(
        output.head(20).to_string(
            index=False
        )
    )


if __name__ == "__main__":
    main()