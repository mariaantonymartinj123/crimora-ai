from __future__ import annotations

import random
import string
from pathlib import Path

import pandas as pd


SOURCE_FILE = Path(
    "data/crime_dataset/crime_dataset_india.csv"
)
OUTPUT_FILE = Path(
    "data/vehicles/vehicles.csv"
)

TARGET_FIRS = 5000
RANDOM_SEED = 52


VEHICLE_DATA = {
    "Motorcycle": [
        ("Honda", "Activa"),
        ("Honda", "Shine"),
        ("TVS", "Apache"),
        ("Bajaj", "Pulsar"),
        ("Royal Enfield", "Classic 350"),
    ],
    "Car": [
        ("Maruti Suzuki", "Swift"),
        ("Hyundai", "i20"),
        ("Tata", "Nexon"),
        ("Honda", "City"),
        ("Toyota", "Glanza"),
    ],
    "SUV": [
        ("Mahindra", "Scorpio"),
        ("Mahindra", "XUV700"),
        ("Hyundai", "Creta"),
        ("Kia", "Seltos"),
        ("Tata", "Harrier"),
    ],
    "Auto Rickshaw": [
        ("Bajaj", "RE"),
        ("TVS", "King"),
        ("Piaggio", "Ape"),
    ],
    "Van": [
        ("Maruti Suzuki", "Eeco"),
        ("Tata", "Winger"),
        ("Force", "Traveller"),
    ],
    "Truck": [
        ("Tata", "Ace"),
        ("Ashok Leyland", "Dost"),
        ("Eicher", "Pro"),
    ],
}

COLORS = [
    "White",
    "Black",
    "Silver",
    "Grey",
    "Red",
    "Blue",
    "Green",
    "Brown",
    "Yellow",
]

VEHICLE_STATUS = [
    "Suspected",
    "Seized",
    "Stolen",
    "Recovered",
    "Under Surveillance",
    "Released",
]

INVOLVEMENT_TYPES = [
    "Used during offence",
    "Escape vehicle",
    "Stolen property",
    "Suspect transport",
    "Evidence carrier",
    "Found near crime scene",
]

STATE_CODES = [
    "KA",
    "TN",
    "KL",
    "MH",
    "AP",
    "TS",
    "DL",
    "GJ",
    "RJ",
    "UP",
]

OWNER_FIRST_NAMES = [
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

OWNER_LAST_NAMES = [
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


def clean_text(value, default: str = "Unknown") -> str:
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


def generate_registration_number() -> str:
    state = random.choice(STATE_CODES)
    district = random.randint(1, 99)
    letters = "".join(
        random.choices(
            string.ascii_uppercase,
            k=2,
        )
    )
    number = random.randint(1, 9999)

    return (
        f"{state}{district:02d}"
        f"{letters}{number:04d}"
    )


def generate_chassis_number() -> str:
    characters = (
        string.ascii_uppercase
        + string.digits
    )

    return "".join(
        random.choices(
            characters,
            k=17,
        )
    )


def generate_engine_number() -> str:
    characters = (
        string.ascii_uppercase
        + string.digits
    )

    return "".join(
        random.choices(
            characters,
            k=12,
        )
    )


def generate_owner_name() -> str:
    return (
        f"{random.choice(OWNER_FIRST_NAMES)} "
        f"{random.choice(OWNER_LAST_NAMES)}"
    )


def main() -> None:
    random.seed(RANDOM_SEED)

    print("Generating vehicle intelligence dataset...")

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Source file not found: {SOURCE_FILE.resolve()}"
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
            "Missing columns: "
            + ", ".join(sorted(missing))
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
    vehicle_id = 1
    used_registration_numbers = set()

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

        vehicles_for_case = random.choices(
            [1, 2, 3],
            weights=[78, 18, 4],
            k=1,
        )[0]

        for _ in range(vehicles_for_case):
            vehicle_type = random.choice(
                list(VEHICLE_DATA.keys())
            )

            manufacturer, model = random.choice(
                VEHICLE_DATA[vehicle_type]
            )

            registration_number = (
                generate_registration_number()
            )

            while (
                registration_number
                in used_registration_numbers
            ):
                registration_number = (
                    generate_registration_number()
                )

            used_registration_numbers.add(
                registration_number
            )

            status = random.choice(
                VEHICLE_STATUS
            )

            rows.append(
                {
                    "vehicle_id": (
                        f"VEH-{vehicle_id:07d}"
                    ),
                    "fir_number": fir_number,
                    "district": district,
                    "crime_type": crime_type,
                    "registration_number": (
                        registration_number
                    ),
                    "vehicle_type": vehicle_type,
                    "manufacturer": manufacturer,
                    "model": model,
                    "color": random.choice(COLORS),
                    "manufacturing_year": (
                        random.randint(2005, 2026)
                    ),
                    "owner_name": generate_owner_name(),
                    "chassis_number": (
                        generate_chassis_number()
                    ),
                    "engine_number": (
                        generate_engine_number()
                    ),
                    "involvement_type": random.choice(
                        INVOLVEMENT_TYPES
                    ),
                    "vehicle_status": status,
                    "insurance_valid": random.choice(
                        [True, True, True, False]
                    ),
                    "gps_available": random.choice(
                        [True, False]
                    ),
                    "vehicle_image_path": (
                        "data/vehicles/images/"
                        f"VEH-{vehicle_id:07d}.jpg"
                    ),
                }
            )

            vehicle_id += 1

        if (index + 1) % 500 == 0:
            print(
                f"Processed {index + 1:,}/"
                f"{sample_size:,} FIRs"
            )

    vehicles = pd.DataFrame(rows)

    vehicles.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8",
    )

    print("\nVehicle dataset generated successfully.")
    print(f"FIRs processed: {sample_size:,}")
    print(f"Vehicle records: {len(vehicles):,}")
    print(f"Output: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    main()