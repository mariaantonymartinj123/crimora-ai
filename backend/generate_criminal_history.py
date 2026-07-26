from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

SOURCE_FILE = Path(
    "data/crime_dataset/crime_dataset_india.csv"
)

OUTPUT_FILE = Path(
    "data/criminal_history/criminal_history.csv"
)

RANDOM_SEED = 42

TOTAL_OFFENDERS = 1200
TARGET_HISTORY_RECORDS = 6000


# ============================================================
# SYNTHETIC DATA VALUES
# ============================================================

FIRST_NAMES = [
    "Ravi",
    "Arjun",
    "Manoj",
    "Karthik",
    "Sanjay",
    "Rahul",
    "Vikram",
    "Imran",
    "Naveen",
    "Prakash",
    "Deepak",
    "Ajay",
    "Ramesh",
    "Suresh",
    "Vinay",
    "Harish",
    "Mahesh",
    "Akash",
    "Nitin",
    "Sameer",
    "Anil",
    "Dinesh",
    "Ganesh",
    "Sunil",
    "Mohan",
    "Shankar",
    "Yash",
    "Abhishek",
    "Farhan",
    "Salman",
    "Amit",
    "Rajesh",
    "Pavan",
    "Manjunath",
    "Lokesh",
    "Shiva",
    "Darshan",
    "Rohan",
    "Kiran",
    "Vijay",
]

FEMALE_FIRST_NAMES = [
    "Anitha",
    "Kavya",
    "Divya",
    "Priya",
    "Sneha",
    "Pooja",
    "Meena",
    "Lakshmi",
    "Asha",
    "Nandini",
    "Deepa",
    "Shreya",
    "Rashmi",
    "Sunitha",
    "Rekha",
    "Neha",
    "Swathi",
    "Bhavana",
    "Anjali",
    "Riya",
]

LAST_NAMES = [
    "Kumar",
    "Rao",
    "Singh",
    "Patel",
    "Sharma",
    "Reddy",
    "Das",
    "Verma",
    "Shetty",
    "Naik",
    "Gowda",
    "Khan",
    "Babu",
    "Jain",
    "Pawar",
    "Kulkarni",
    "Joshi",
    "Iyer",
    "Nair",
    "Hegde",
    "Murthy",
    "Prasad",
    "Ali",
    "Ahmed",
    "Pillai",
]

MIDDLE_NAMES = [
    "K",
    "M",
    "S",
    "R",
    "V",
    "N",
    "A",
    "P",
    "D",
    "B",
    "Raj",
    "Dev",
    "Sai",
    "Prasad",
    "Mohan",
    "Kiran",
    "Kumar",
    "Shankar",
    "Anand",
    "Krishna",
]

GENDERS = [
    "Male",
    "Female",
    "Other",
]

ARREST_STATUSES = [
    "Arrested",
    "Not Arrested",
    "On Bail",
    "Wanted",
    "Absconding",
]

MODUS_OPERANDI = [
    "Forced entry during late night hours",
    "Targeted isolated victims",
    "Used stolen vehicle for escape",
    "Used false identity documents",
    "Operated through online communication",
    "Threatened victim with a weapon",
    "Targeted unattended property",
    "Used duplicate keys",
    "Coordinated with known associates",
    "Exploited weak digital credentials",
    "Observed victim routine before offence",
    "Used a rented vehicle during the offence",
    "Changed mobile SIM after the offence",
    "Destroyed or concealed physical evidence",
    "Posed as an authorised service worker",
    "Targeted crowded public locations",
    "Used social engineering to gain trust",
    "Operated during low police-patrol hours",
    "Transferred stolen property through associates",
    "Used multiple bank accounts to move funds",
]

VIOLENT_KEYWORDS = [
    "homicide",
    "murder",
    "assault",
    "kidnapping",
    "robbery",
    "rape",
    "violence",
    "weapon",
    "hurt",
    "attack",
    "manslaughter",
]

SERIOUS_KEYWORDS = [
    "cyber",
    "fraud",
    "burglary",
    "theft",
    "trafficking",
    "extortion",
    "arson",
    "narcotic",
    "drug",
    "smuggling",
]


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def make_offender_name(
    used_names: set[str],
    gender: str,
) -> str:
    """
    Generate a unique synthetic offender name.

    The previous version could enter an infinite loop because
    the number of requested offenders exceeded the available
    first-name and last-name combinations.
    """

    first_name_pool = (
        FEMALE_FIRST_NAMES
        if gender == "Female"
        else FIRST_NAMES
    )

    for _ in range(200):
        name_format = random.choice(
            [
                "first last",
                "first middle last",
                "first initial last",
            ]
        )

        first_name = random.choice(
            first_name_pool
        )

        last_name = random.choice(
            LAST_NAMES
        )

        middle_name = random.choice(
            MIDDLE_NAMES
        )

        if name_format == "first middle last":
            name = (
                f"{first_name} "
                f"{middle_name} "
                f"{last_name}"
            )

        elif name_format == "first initial last":
            name = (
                f"{first_name} "
                f"{middle_name[0]}. "
                f"{last_name}"
            )

        else:
            name = (
                f"{first_name} "
                f"{last_name}"
            )

        if name not in used_names:
            used_names.add(name)
            return name

    unique_number = len(used_names) + 1

    fallback_name = (
        f"{random.choice(first_name_pool)} "
        f"{random.choice(LAST_NAMES)} "
        f"{unique_number:04d}"
    )

    used_names.add(fallback_name)

    return fallback_name


def safe_text(
    value,
    default: str = "Unknown",
) -> str:
    if pd.isna(value):
        return default

    text = str(value).strip()

    if not text:
        return default

    return text


def parse_date(value) -> date:
    parsed = pd.to_datetime(
        value,
        dayfirst=True,
        errors="coerce",
    )

    if pd.isna(parsed):
        return date(2020, 1, 1)

    return parsed.date()


def normalize_report_number(value) -> str:
    """
    Convert the original report number into a stable FIR ID.
    """

    if pd.isna(value):
        return ""

    raw_value = str(value).strip()

    try:
        numeric_value = int(
            float(raw_value)
        )

        return (
            f"IND-CRIME-"
            f"{numeric_value:07d}"
        )

    except ValueError:
        cleaned_value = (
            raw_value
            .replace(" ", "-")
            .replace("/", "-")
        )

        return (
            f"IND-CRIME-"
            f"{cleaned_value}"
        )


def is_violent_crime(
    crime_type: str,
) -> int:
    lowered = crime_type.lower()

    return int(
        any(
            keyword in lowered
            for keyword in VIOLENT_KEYWORDS
        )
    )


def is_serious_crime(
    crime_type: str,
) -> int:
    lowered = crime_type.lower()

    return int(
        any(
            keyword in lowered
            for keyword in SERIOUS_KEYWORDS
        )
    )


def determine_case_outcome(
    case_closed_value: str,
) -> str:
    normalized = (
        case_closed_value
        .strip()
        .lower()
    )

    if normalized in {
        "yes",
        "true",
        "1",
        "closed",
    }:
        return random.choices(
            [
                "Convicted",
                "Acquitted",
                "Closed",
            ],
            weights=[
                48,
                22,
                30,
            ],
            k=1,
        )[0]

    return random.choices(
        [
            "Under Investigation",
            "Chargesheet Filed",
            "Trial Pending",
        ],
        weights=[
            48,
            30,
            22,
        ],
        k=1,
    )[0]


def determine_arrest_status(
    crime_type: str,
) -> str:
    violent = is_violent_crime(
        crime_type
    )

    if violent:
        weights = [
            52,
            8,
            18,
            12,
            10,
        ]
    else:
        weights = [
            40,
            16,
            22,
            13,
            9,
        ]

    return random.choices(
        ARREST_STATUSES,
        weights=weights,
        k=1,
    )[0]


def calculate_risk_score(
    total_cases: int,
    convictions: int,
    violent_cases: int,
    serious_cases: int,
    absconding_cases: int,
    wanted_cases: int,
) -> int:
    score = 10

    score += total_cases * 6
    score += convictions * 8
    score += violent_cases * 7
    score += serious_cases * 4
    score += absconding_cases * 10
    score += wanted_cases * 7

    score += random.randint(
        0,
        6,
    )

    return min(
        max(score, 1),
        100,
    )


def risk_category(
    score: int,
) -> str:
    if score >= 85:
        return "Critical"

    if score >= 65:
        return "High"

    if score >= 40:
        return "Medium"

    return "Low"


def validate_source_columns(
    crimes: pd.DataFrame,
) -> None:
    required_columns = {
        "Report Number",
        "Date of Occurrence",
        "City",
        "Crime Description",
        "Case Closed",
    }

    missing_columns = (
        required_columns
        - set(crimes.columns)
    )

    if missing_columns:
        missing_text = ", ".join(
            sorted(missing_columns)
        )

        raise ValueError(
            "The crime dataset is missing "
            f"required columns: {missing_text}"
        )


# ============================================================
# MAIN GENERATOR
# ============================================================

def main() -> None:
    random.seed(
        RANDOM_SEED
    )

    print(
        "Starting criminal-history generator..."
    )

    if not SOURCE_FILE.exists():
        print(
            "\nERROR: Source dataset not found."
        )

        print(
            f"Expected file: {SOURCE_FILE.resolve()}"
        )

        return

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    print(
        f"Reading crime dataset: {SOURCE_FILE}"
    )

    crimes = pd.read_csv(
        SOURCE_FILE,
        low_memory=False,
        encoding_errors="ignore",
    )

    print(
        f"Crime records loaded: {len(crimes):,}"
    )

    validate_source_columns(
        crimes
    )

    crimes = crimes.dropna(
        subset=[
            "Report Number",
            "Crime Description",
            "City",
        ]
    ).copy()

    crimes["fir_number"] = crimes[
        "Report Number"
    ].apply(
        normalize_report_number
    )

    crimes = crimes[
        crimes["fir_number"] != ""
    ].copy()

    print(
        f"Valid crime records: {len(crimes):,}"
    )

    city_list = (
        crimes["City"]
        .dropna()
        .astype(str)
        .str.strip()
        .replace("", pd.NA)
        .dropna()
        .unique()
        .tolist()
    )

    if not city_list:
        city_list = [
            "Unknown District"
        ]

    print(
        "Generating synthetic offender profiles..."
    )

    used_names: set[str] = set()
    offenders: list[dict] = []

    for index in range(
        TOTAL_OFFENDERS
    ):
        gender = random.choices(
            GENDERS,
            weights=[
                78,
                20,
                2,
            ],
            k=1,
        )[0]

        offender = {
            "criminal_id": (
                f"CR-{index + 1:05d}"
            ),
            "criminal_name": (
                make_offender_name(
                    used_names=used_names,
                    gender=gender,
                )
            ),
            "age": random.randint(
                18,
                67,
            ),
            "gender": gender,
            "home_district": (
                random.choice(
                    city_list
                )
            ),
        }

        offenders.append(
            offender
        )

        if (
            index + 1
        ) % 200 == 0:
            print(
                "Generated offender profiles: "
                f"{index + 1:,}/"
                f"{TOTAL_OFFENDERS:,}"
            )

    sample_size = min(
        TARGET_HISTORY_RECORDS,
        len(crimes),
    )

    print(
        f"Selecting {sample_size:,} FIR records..."
    )

    selected_crimes = crimes.sample(
        n=sample_size,
        random_state=RANDOM_SEED,
    ).reset_index(
        drop=True
    )

    offender_weights: list[int] = []

    for index in range(
        TOTAL_OFFENDERS
    ):
        if index < 60:
            weight = 14

        elif index < 180:
            weight = 8

        elif index < 400:
            weight = 4

        else:
            weight = 1

        offender_weights.append(
            weight
        )

    assigned_offenders = random.choices(
        offenders,
        weights=offender_weights,
        k=sample_size,
    )

    print(
        "Building linked criminal-history records..."
    )

    history_rows: list[dict] = []

    for row_index, crime_row in (
        selected_crimes.iterrows()
    ):
        offender = assigned_offenders[
            row_index
        ]

        crime_type = safe_text(
            crime_row.get(
                "Crime Description"
            ),
            "Unknown Crime",
        )

        district = safe_text(
            crime_row.get(
                "City"
            ),
            "Unknown District",
        )

        incident_date = parse_date(
            crime_row.get(
                "Date of Occurrence"
            )
        )

        arrest_status = (
            determine_arrest_status(
                crime_type
            )
        )

        arrest_delay = random.randint(
            0,
            45,
        )

        arrest_date = (
            incident_date
            + timedelta(
                days=arrest_delay
            )
        )

        case_outcome = (
            determine_case_outcome(
                safe_text(
                    crime_row.get(
                        "Case Closed"
                    ),
                    "No",
                )
            )
        )

        history_row = {
            "criminal_id": (
                offender["criminal_id"]
            ),
            "criminal_name": (
                offender[
                    "criminal_name"
                ]
            ),
            "age": offender["age"],
            "gender": offender["gender"],
            "home_district": (
                offender[
                    "home_district"
                ]
            ),
            "fir_number": (
                crime_row[
                    "fir_number"
                ]
            ),
            "crime_type": crime_type,
            "district": district,
            "incident_date": (
                incident_date.isoformat()
            ),
            "arrest_date": (
                arrest_date.isoformat()
                if arrest_status
                in {
                    "Arrested",
                    "On Bail",
                }
                else ""
            ),
            "arrest_status": (
                arrest_status
            ),
            "case_outcome": (
                case_outcome
            ),
            "modus_operandi": (
                random.choice(
                    MODUS_OPERANDI
                )
            ),
            "violent_flag": (
                is_violent_crime(
                    crime_type
                )
            ),
            "serious_flag": (
                is_serious_crime(
                    crime_type
                )
            ),
        }

        history_rows.append(
            history_row
        )

        processed = row_index + 1

        if processed % 1000 == 0:
            print(
                "Linked history records: "
                f"{processed:,}/"
                f"{sample_size:,}"
            )

    history_df = pd.DataFrame(
        history_rows
    )

    print(
        "Calculating offender-level risk scores..."
    )

    offender_summary = (
        history_df.groupby(
            [
                "criminal_id",
                "criminal_name",
            ],
            as_index=False,
        )
        .agg(
            total_cases=(
                "fir_number",
                "count",
            ),
            convictions=(
                "case_outcome",
                lambda series: int(
                    (
                        series
                        == "Convicted"
                    ).sum()
                ),
            ),
            violent_cases=(
                "violent_flag",
                "sum",
            ),
            serious_cases=(
                "serious_flag",
                "sum",
            ),
            absconding_cases=(
                "arrest_status",
                lambda series: int(
                    (
                        series
                        == "Absconding"
                    ).sum()
                ),
            ),
            wanted_cases=(
                "arrest_status",
                lambda series: int(
                    (
                        series
                        == "Wanted"
                    ).sum()
                ),
            ),
        )
    )

    offender_summary[
        "risk_score"
    ] = offender_summary.apply(
        lambda row: calculate_risk_score(
            total_cases=int(
                row["total_cases"]
            ),
            convictions=int(
                row["convictions"]
            ),
            violent_cases=int(
                row["violent_cases"]
            ),
            serious_cases=int(
                row["serious_cases"]
            ),
            absconding_cases=int(
                row[
                    "absconding_cases"
                ]
            ),
            wanted_cases=int(
                row["wanted_cases"]
            ),
        ),
        axis=1,
    )

    offender_summary[
        "risk_level"
    ] = offender_summary[
        "risk_score"
    ].apply(
        risk_category
    )

    history_df = history_df.merge(
        offender_summary[
            [
                "criminal_id",
                "total_cases",
                "convictions",
                "violent_cases",
                "serious_cases",
                "risk_score",
                "risk_level",
            ]
        ],
        on="criminal_id",
        how="left",
    )

    history_df = history_df.sort_values(
        by=[
            "criminal_id",
            "incident_date",
            "fir_number",
        ],
        ascending=[
            True,
            True,
            True,
        ],
    ).reset_index(
        drop=True
    )

    print(
        f"Saving CSV to: {OUTPUT_FILE}"
    )

    history_df.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8",
    )

    unique_offenders = (
        history_df[
            "criminal_id"
        ].nunique()
    )

    repeat_offenders = int(
        (
            offender_summary[
                "total_cases"
            ]
            > 1
        ).sum()
    )

    high_risk_offenders = int(
        offender_summary[
            "risk_level"
        ].isin(
            [
                "High",
                "Critical",
            ]
        ).sum()
    )

    print(
        "\n"
        + "=" * 60
    )

    print(
        "CRIMINAL-HISTORY DATASET GENERATED SUCCESSFULLY"
    )

    print(
        "=" * 60
    )

    print(
        f"Output file       : {OUTPUT_FILE.resolve()}"
    )

    print(
        f"History records   : {len(history_df):,}"
    )

    print(
        f"Unique offenders  : {unique_offenders:,}"
    )

    print(
        f"Repeat offenders  : {repeat_offenders:,}"
    )

    print(
        f"High-risk persons : {high_risk_offenders:,}"
    )

    print(
        "\nRisk-level distribution:"
    )

    print(
        offender_summary[
            "risk_level"
        ]
        .value_counts()
        .to_string()
    )

    print(
        "\nSample records:"
    )

    sample_columns = [
        "criminal_id",
        "criminal_name",
        "fir_number",
        "crime_type",
        "district",
        "arrest_status",
        "case_outcome",
        "risk_score",
        "risk_level",
    ]

    print(
        history_df[
            sample_columns
        ]
        .head(10)
        .to_string(
            index=False
        )
    )


if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print(
            "\nGeneration stopped by the user."
        )

    except Exception as error:
        print(
            "\nCriminal-history generation failed."
        )

        print(
            f"Error type: "
            f"{type(error).__name__}"
        )

        print(
            f"Error message: {error}"
        )

        raise