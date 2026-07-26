from pathlib import Path

import pandas as pd


DATASETS = [
    Path("data/crime_dataset/crime_dataset_india.csv"),
    Path(
        "data/district_analytics/"
        "india_district_crime_2014_2023_30k.csv"
    ),
]


for file_path in DATASETS:
    print("\n" + "=" * 80)
    print(f"FILE: {file_path}")

    if not file_path.exists():
        print("File not found.")
        continue

    dataframe = pd.read_csv(
        file_path,
        low_memory=False,
        encoding_errors="ignore",
    )

    print(f"\nRows: {len(dataframe)}")
    print(f"Columns: {len(dataframe.columns)}")

    print("\nColumn names:")
    for column in dataframe.columns:
        print(f"- {column}")

    print("\nFirst five rows:")
    print(dataframe.head().to_string())

    print("\nMissing values:")
    print(dataframe.isnull().sum().to_string())