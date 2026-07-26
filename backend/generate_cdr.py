from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd


SOURCE_FILE = Path(
    "data/crime_dataset/crime_dataset_india.csv"
)

OUTPUT_FILE = Path(
    "data/cdr/call_detail_records.csv"
)

TARGET_FIRS = 3000
RANDOM_SEED = 52


CALL_TYPES = [
    "Incoming",
    "Outgoing",
    "Missed",
]

NETWORKS = [
    "Jio",
    "Airtel",
    "Vi",
    "BSNL",
]

RISK_LEVELS = [
    "Low",
    "Medium",
    "High",
    "Critical",
]

FIRST_NAMES = [
    "Arun",
    "Ravi",
    "Suresh",
    "Kiran",
    "Manoj",
    "Rahul",
    "Vijay",
    "Anitha",
    "Kavya",
    "Priya",
    "Divya",
    "Nandini",
]

LAST_NAMES = [
    "Kumar",
    "Rao",
    "Gowda",
    "Shetty",
    "Reddy",
    "Naik",
    "Singh",
    "Sharma",
    "Verma",
    "Patel",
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


def generate_name() -> str:
    return (
        f"{random.choice(FIRST_NAMES)} "
        f"{random.choice(LAST_NAMES)}"
    )


def generate_phone_number() -> str:
    first_digit = random.choice(
        ["6", "7", "8", "9"]
    )

    remaining = "".join(
        random.choices(
            "0123456789",
            k=9,
        )
    )

    return f"+91{first_digit}{remaining}"


def calculate_risk(
    duration_seconds: int,
    is_frequent_contact: bool,
    location_match: bool,
) -> str:
    score = 0

    if duration_seconds >= 600:
        score += 2
    elif duration_seconds >= 180:
        score += 1

    if is_frequent_contact:
        score += 2

    if location_match:
        score += 2

    if score >= 5:
        return "Critical"

    if score >= 3:
        return "High"

    if score >= 1:
        return "Medium"

    return "Low"


def main() -> None:
    random.seed(RANDOM_SEED)

    print("Generating CDR dataset...")

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Source file not found: "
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

    sample_size = min(
        TARGET_FIRS,
        len(crimes),
    )

    sampled = crimes.sample(
        n=sample_size,
        random_state=RANDOM_SEED,
    ).reset_index(drop=True)

    rows = []
    call_id = 1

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

        call_count = random.choices(
            [2, 3, 4, 5, 6],
            weights=[20, 30, 25, 15, 10],
            k=1,
        )[0]

        primary_name = generate_name()
        primary_number = generate_phone_number()

        for _ in range(call_count):
            contact_name = generate_name()
            contact_number = generate_phone_number()

            call_type = random.choice(
                CALL_TYPES
            )

            duration_seconds = (
                0
                if call_type == "Missed"
                else random.randint(10, 1800)
            )

            call_time = (
                incident_date
                + timedelta(
                    hours=random.randint(-120, 240),
                    minutes=random.randint(0, 59),
                )
            )

            is_frequent_contact = random.choices(
                [True, False],
                weights=[35, 65],
                k=1,
            )[0]

            location_match = random.choices(
                [True, False],
                weights=[30, 70],
                k=1,
            )[0]

            risk_level = calculate_risk(
                duration_seconds=duration_seconds,
                is_frequent_contact=is_frequent_contact,
                location_match=location_match,
            )

            rows.append(
                {
                    "call_id": (
                        f"CDR-{call_id:08d}"
                    ),
                    "fir_number": fir_number,
                    "district": district,
                    "crime_type": crime_type,
                    "call_time": (
                        call_time.strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )
                    ),
                    "caller_name": primary_name,
                    "caller_number": primary_number,
                    "receiver_name": contact_name,
                    "receiver_number": contact_number,
                    "call_type": call_type,
                    "duration_seconds": duration_seconds,
                    "network_provider": random.choice(
                        NETWORKS
                    ),
                    "tower_location": (
                        f"{district} Tower "
                        f"{random.randint(1, 50)}"
                    ),
                    "imei_number": "".join(
                        random.choices(
                            "0123456789",
                            k=15,
                        )
                    ),
                    "is_frequent_contact": (
                        is_frequent_contact
                    ),
                    "location_match": location_match,
                    "risk_level": risk_level,
                    "is_suspicious": (
                        risk_level in {
                            "High",
                            "Critical",
                        }
                    ),
                    "remarks": (
                        f"{call_type} call linked to "
                        f"{fir_number}."
                    ),
                }
            )

            call_id += 1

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

    print("\nCDR dataset generated successfully.")
    print(f"FIRs processed: {sample_size:,}")
    print(f"Call records: {len(dataframe):,}")
    print(f"Output: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    main()