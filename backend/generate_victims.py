from __future__ import annotations

import random
from pathlib import Path

import pandas as pd


SOURCE_FILE = Path(
    "data/crime_dataset/crime_dataset_india.csv"
)

OUTPUT_FILE = Path(
    "data/victims/victims.csv"
)

RANDOM_SEED = 52
TARGET_RECORDS = 8000


FIRST_NAMES_MALE = [
    "Arun", "Ravi", "Suresh", "Kiran", "Manoj",
    "Rahul", "Vijay", "Ajay", "Naveen", "Ramesh",
    "Karthik", "Vinay", "Anil", "Deepak", "Mahesh",
]

FIRST_NAMES_FEMALE = [
    "Anitha", "Kavya", "Divya", "Priya", "Sneha",
    "Pooja", "Meena", "Lakshmi", "Asha", "Nandini",
    "Deepa", "Shreya", "Rashmi", "Sunitha", "Rekha",
]

LAST_NAMES = [
    "Kumar", "Rao", "Singh", "Patel", "Sharma",
    "Reddy", "Das", "Verma", "Shetty", "Naik",
    "Gowda", "Khan", "Babu", "Jain", "Pawar",
]

OCCUPATIONS = [
    "Student",
    "Teacher",
    "Shopkeeper",
    "Private Employee",
    "Government Employee",
    "Farmer",
    "Driver",
    "Homemaker",
    "Business Owner",
    "Retired",
    "Daily Wage Worker",
    "Engineer",
    "Healthcare Worker",
    "Unemployed",
]

RELATIONSHIPS = [
    "Complainant",
    "Direct Victim",
    "Witness-Victim",
    "Family Member",
]

INJURY_LEVELS = [
    "None",
    "Minor",
    "Moderate",
    "Severe",
    "Fatal",
]

SUPPORT_STATUS = [
    "Not Required",
    "Counselling Recommended",
    "Medical Support Provided",
    "Legal Aid Provided",
    "Protection Requested",
]

VULNERABILITY_TYPES = [
    "None",
    "Child",
    "Senior Citizen",
    "Person with Disability",
    "Economically Vulnerable",
    "Migrant Worker",
]


def safe_text(
    value,
    default: str = "Unknown",
) -> str:
    if pd.isna(value):
        return default

    text = str(value).strip()

    return text or default


def normalize_fir_number(value) -> str:
    if pd.isna(value):
        return ""

    raw = str(value).strip()

    try:
        number = int(float(raw))
        return f"IND-CRIME-{number:07d}"

    except ValueError:
        cleaned = (
            raw.replace(" ", "-")
            .replace("/", "-")
        )

        return f"IND-CRIME-{cleaned}"


def clean_age(value) -> int:
    try:
        age = int(float(value))

        if 0 <= age <= 110:
            return age

    except (TypeError, ValueError):
        pass

    return random.randint(5, 82)


def normalize_gender(value) -> str:
    text = safe_text(
        value,
        "Unknown",
    ).lower()

    if text in {
        "m",
        "male",
    }:
        return "Male"

    if text in {
        "f",
        "female",
    }:
        return "Female"

    if text in {
        "other",
        "transgender",
    }:
        return "Other"

    return random.choices(
        ["Male", "Female", "Other"],
        weights=[52, 46, 2],
        k=1,
    )[0]


def make_name(
    gender: str,
    used_names: set[str],
) -> str:
    pool = (
        FIRST_NAMES_FEMALE
        if gender == "Female"
        else FIRST_NAMES_MALE
    )

    for _ in range(100):
        name = (
            f"{random.choice(pool)} "
            f"{random.choice(LAST_NAMES)}"
        )

        if name not in used_names:
            used_names.add(name)
            return name

    fallback = (
        f"{random.choice(pool)} "
        f"{random.choice(LAST_NAMES)} "
        f"{len(used_names) + 1}"
    )

    used_names.add(fallback)

    return fallback


def classify_vulnerability(
    age: int,
) -> str:
    if age < 18:
        return "Child"

    if age >= 60:
        return "Senior Citizen"

    return random.choices(
        VULNERABILITY_TYPES,
        weights=[68, 0, 0, 7, 15, 10],
        k=1,
    )[0]


def determine_injury_level(
    crime_type: str,
) -> str:
    text = crime_type.lower()

    violent_keywords = [
        "homicide",
        "murder",
        "assault",
        "robbery",
        "kidnapping",
        "rape",
        "sexual",
        "attack",
    ]

    if any(
        keyword in text
        for keyword in violent_keywords
    ):
        return random.choices(
            INJURY_LEVELS,
            weights=[8, 24, 30, 28, 10],
            k=1,
        )[0]

    return random.choices(
        INJURY_LEVELS,
        weights=[68, 20, 9, 3, 0],
        k=1,
    )[0]


def main() -> None:
    random.seed(
        RANDOM_SEED
    )

    print(
        "Starting victim dataset generator..."
    )

    if not SOURCE_FILE.exists():
        print(
            f"Source file not found: {SOURCE_FILE}"
        )
        return

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    crimes = pd.read_csv(
        SOURCE_FILE,
        low_memory=False,
        encoding_errors="ignore",
    )

    required = {
        "Report Number",
        "City",
        "Crime Description",
        "Victim Age",
        "Victim Gender",
    }

    missing = required - set(
        crimes.columns
    )

    if missing:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(
                sorted(missing)
            )
        )

    crimes = crimes.dropna(
        subset=[
            "Report Number",
            "City",
            "Crime Description",
        ]
    ).copy()

    sample_size = min(
        TARGET_RECORDS,
        len(crimes),
    )

    sampled = crimes.sample(
        n=sample_size,
        random_state=RANDOM_SEED,
    ).reset_index(
        drop=True
    )

    used_names: set[str] = set()
    rows: list[dict] = []

    print(
        f"Generating {sample_size:,} victim records..."
    )

    for index, row in sampled.iterrows():
        fir_number = normalize_fir_number(
            row["Report Number"]
        )

        gender = normalize_gender(
            row.get("Victim Gender")
        )

        age = clean_age(
            row.get("Victim Age")
        )

        crime_type = safe_text(
            row.get("Crime Description"),
            "Unknown Crime",
        )

        vulnerability = (
            classify_vulnerability(age)
        )

        injury_level = determine_injury_level(
            crime_type
        )

        victim_status = (
            "Deceased"
            if injury_level == "Fatal"
            else "Alive"
        )

        rows.append(
            {
                "victim_id": (
                    f"VIC-{index + 1:06d}"
                ),
                "victim_name": make_name(
                    gender=gender,
                    used_names=used_names,
                ),
                "age": age,
                "gender": gender,
                "occupation": random.choice(
                    OCCUPATIONS
                ),
                "district": safe_text(
                    row.get("City"),
                    "Unknown District",
                ),
                "fir_number": fir_number,
                "crime_type": crime_type,
                "relationship_to_case": (
                    random.choices(
                        RELATIONSHIPS,
                        weights=[25, 58, 10, 7],
                        k=1,
                    )[0]
                ),
                "injury_level": injury_level,
                "victim_status": victim_status,
                "vulnerability_type": (
                    vulnerability
                ),
                "support_status": (
                    random.choice(
                        SUPPORT_STATUS
                    )
                ),
                "identity_protected": (
                    random.choices(
                        [1, 0],
                        weights=[18, 82],
                        k=1,
                    )[0]
                ),
            }
        )

        if (
            index + 1
        ) % 1000 == 0:
            print(
                f"Generated {index + 1:,}/"
                f"{sample_size:,} records"
            )

    victims = pd.DataFrame(
        rows
    )

    victims.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8",
    )

    print(
        "\nVictim dataset generated successfully."
    )

    print(
        f"Output file: {OUTPUT_FILE.resolve()}"
    )

    print(
        f"Total records: {len(victims):,}"
    )

    print(
        f"Child victims: "
        f"{(victims['age'] < 18).sum():,}"
    )

    print(
        f"Senior victims: "
        f"{(victims['age'] >= 60).sum():,}"
    )

    print(
        f"Protected identities: "
        f"{victims['identity_protected'].sum():,}"
    )

    print(
        "\nSample records:"
    )

    print(
        victims.head(10).to_string(
            index=False
        )
    )


if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print(
            "\nGeneration stopped."
        )

    except Exception as error:
        print(
            f"\nGeneration failed: {error}"
        )
        raise