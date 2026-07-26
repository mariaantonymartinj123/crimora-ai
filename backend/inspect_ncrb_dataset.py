from __future__ import annotations

from pathlib import Path

import pandas as pd


DATASET_DIR = Path(
    r"C:\Users\prade\proj\ksp-crime-ai\datasets\kaggle\crime_in_india\crime"
)

OUTPUT_FILE = Path(
    "data/ncrb/ncrb_dataset_inventory.csv"
)


def read_preview(file_path: Path) -> tuple[list[str], int]:
    try:
        if file_path.suffix.lower() == ".csv":
            dataframe = pd.read_csv(
                file_path,
                nrows=5,
                low_memory=False,
                encoding_errors="ignore",
            )
        else:
            dataframe = pd.read_excel(
                file_path,
                nrows=5,
            )

        return (
            [str(column) for column in dataframe.columns],
            len(dataframe.columns),
        )

    except Exception as error:
        return (
            [f"READ_ERROR: {error}"],
            0,
        )


def main() -> None:
    print("Inspecting NCRB dataset files...")

    if not DATASET_DIR.exists():
        raise FileNotFoundError(
            f"NCRB folder not found: {DATASET_DIR}"
        )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    supported_files = sorted(
        [
            file_path
            for file_path in DATASET_DIR.rglob("*")
            if file_path.is_file()
            and file_path.suffix.lower()
            in {
                ".csv",
                ".xlsx",
                ".xls",
            }
        ]
    )

    rows: list[dict] = []

    for index, file_path in enumerate(
        supported_files,
        start=1,
    ):
        columns, column_count = read_preview(
            file_path
        )

        rows.append(
            {
                "file_name": file_path.name,
                "full_path": str(file_path),
                "file_type": file_path.suffix.lower(),
                "size_kb": round(
                    file_path.stat().st_size / 1024,
                    2,
                ),
                "column_count": column_count,
                "columns": " | ".join(columns),
            }
        )

        print(
            f"[{index}/{len(supported_files)}] "
            f"{file_path.name}"
        )

    inventory = pd.DataFrame(rows)

    inventory.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8",
    )

    print("\nNCRB inspection completed.")
    print(f"Files found: {len(inventory)}")
    print(f"Inventory saved to: {OUTPUT_FILE.resolve()}")

    print("\nFirst 10 files:")
    print(
        inventory[
            [
                "file_name",
                "column_count",
                "columns",
            ]
        ]
        .head(10)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()