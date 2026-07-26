from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd


SOURCE_FILE = Path(
    "data/crime_dataset/crime_dataset_india.csv"
)

OUTPUT_FILE = Path(
    "data/cctv/cctv_records.csv"
)

TARGET_FIRS = 3000
RANDOM_SEED = 52


CAMERA_TYPES = [
    "Traffic Camera",
    "Shop Camera",
    "Residential Camera",
    "Police Camera",
    "ATM Camera",
    "Toll Camera",
]

DETECTION_TYPES = [
    "Person Detected",
    "Vehicle Detected",
    "Number Plate Detected",
    "Suspicious Movement",
    "Weapon Detected",
    "Face Detected",
]

EVIDENCE_STATUS = [
    "Verified",
    "Under Review",
    "Matched",
    "Unclear",
]

LOCATIONS = [
    "Main Road Junction",
    "Bus Stand",
    "Railway Station",
    "Market Area",
    "ATM Entrance",
    "Residential Street",
    "Shopping Complex",
    "Toll Plaza",
    "Police Checkpost",
]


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
        return f"IND-CRIME-{int(float(raw)):07d}"
    except ValueError:
        return raw


def parse_date(value) -> datetime:
    parsed = pd.to_datetime(
        value,
        errors="coerce",
    )

    if pd.isna(parsed):
        return datetime(2025, 1, 1) + timedelta(
            days=random.randint(0, 500)
        )

    return parsed.to_pydatetime()


def main() -> None:
    random.seed(RANDOM_SEED)

    print("Generating CCTV intelligence dataset...")

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Source file not found: {SOURCE_FILE.resolve()}"
        )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    Path("data/cctv/footage").mkdir(
        parents=True,
        exist_ok=True,
    )

    Path("data/cctv/snapshots").mkdir(
        parents=True,
        exist_ok=True,
    )

    crimes = pd.read_csv(
        SOURCE_FILE,
        low_memory=False,
        encoding_errors="ignore",
    )

    sample_size = min(
        TARGET_FIRS,
        len(crimes),
    )

    sampled = crimes.sample(
        n=sample_size,
        random_state=RANDOM_SEED,
    ).reset_index(drop=True)

    rows = []
    cctv_id = 1

    for index, crime in sampled.iterrows():
        fir_number = normalize_fir(
            crime.get("Report Number")
        )

        district = clean_text(
            crime.get("City"),
            "Unknown District",
        )

        crime_type = clean_text(
            crime.get("Crime Description"),
            "Unknown Crime",
        )

        incident_date = parse_date(
            crime.get("Date of Occurrence")
            or crime.get("Date Reported")
        )

        record_count = random.choices(
            [1, 2, 3],
            weights=[70, 24, 6],
            k=1,
        )[0]

        for _ in range(record_count):
            camera_id = f"CCTV-{cctv_id:07d}"

            captured_at = incident_date + timedelta(
                minutes=random.randint(-120, 240)
            )

            confidence = round(
                random.uniform(55.0, 99.5),
                2,
            )

            detection_type = random.choice(
                DETECTION_TYPES
            )

            rows.append(
                {
                    "cctv_id": camera_id,
                    "fir_number": fir_number,
                    "district": district,
                    "crime_type": crime_type,
                    "camera_type": random.choice(
                        CAMERA_TYPES
                    ),
                    "camera_location": (
                        f"{random.choice(LOCATIONS)}, "
                        f"{district}"
                    ),
                    "captured_at": (
                        captured_at.strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )
                    ),
                    "detection_type": detection_type,
                    "confidence_score": confidence,
                    "face_detected": (
                        detection_type
                        == "Face Detected"
                    ),
                    "vehicle_detected": (
                        detection_type
                        in {
                            "Vehicle Detected",
                            "Number Plate Detected",
                        }
                    ),
                    "number_plate_detected": (
                        detection_type
                        == "Number Plate Detected"
                    ),
                    "evidence_status": random.choice(
                        EVIDENCE_STATUS
                    ),
                    "footage_path": (
                        "data/cctv/footage/"
                        f"{camera_id}.mp4"
                    ),
                    "snapshot_path": (
                        "data/cctv/snapshots/"
                        f"{camera_id}.jpg"
                    ),
                    "remarks": (
                        f"{detection_type} linked to "
                        f"{fir_number}."
                    ),
                }
            )

            cctv_id += 1

        if (index + 1) % 500 == 0:
            print(
                f"Processed {index + 1:,}/"
                f"{sample_size:,} FIRs"
            )

    dataframe = pd.DataFrame(rows)

    dataframe.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8",
    )

    print("\nCCTV dataset generated successfully.")
    print(f"FIRs processed: {sample_size:,}")
    print(f"CCTV records: {len(dataframe):,}")
    print(f"Output: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    main()