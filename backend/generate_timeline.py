from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd


SOURCE_FILE = Path("data/crime_dataset/crime_dataset_india.csv")
OUTPUT_FILE = Path("data/timeline/investigation_timeline.csv")

TARGET_FIRS = 3000
RANDOM_SEED = 52


EVENTS = [
    ("FIR Registered", "Completed"),
    ("Investigation Assigned", "Completed"),
    ("Crime Scene Visited", "Completed"),
    ("Evidence Collected", "Completed"),
    ("Witness Statements Recorded", "Completed"),
    ("Suspect Identified", "Completed"),
    ("Accused Questioned", "Completed"),
    ("Accused Arrested", "Completed"),
    ("Forensic Report Received", "Completed"),
    ("Chargesheet Filed", "Completed"),
    ("Case Sent to Court", "Completed"),
]

OFFICERS = [
    "Inspector Arun Kumar",
    "Inspector Kavya Rao",
    "Sub-Inspector Ravi Gowda",
    "Sub-Inspector Priya Shetty",
    "Inspector Manoj Reddy",
    "Sub-Inspector Nandini Naik",
]


def clean_text(value, default="Unknown") -> str:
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
        return datetime(2024, 1, 1) + timedelta(
            days=random.randint(0, 700)
        )

    return parsed.to_pydatetime()


def main() -> None:
    random.seed(RANDOM_SEED)

    print("Generating investigation timeline dataset...")

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Source file not found: {SOURCE_FILE}"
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

    crimes = crimes.sample(
        n=sample_size,
        random_state=RANDOM_SEED,
    ).reset_index(drop=True)

    rows = []
    timeline_id = 1

    for index, crime in crimes.iterrows():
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

        start_date = parse_date(
            crime.get("Date Reported")
            or crime.get("Date of Occurrence")
        )

        event_count = random.randint(4, len(EVENTS))
        selected_events = EVENTS[:event_count]

        current_date = start_date

        for event_index, (event_name, default_status) in enumerate(
            selected_events
        ):
            if event_index > 0:
                current_date += timedelta(
                    days=random.randint(1, 20)
                )

            is_last = event_index == len(selected_events) - 1

            status = default_status

            if is_last and event_count < len(EVENTS):
                status = random.choice(
                    ["Pending", "In Progress"]
                )

            rows.append(
                {
                    "timeline_id": f"TL-{timeline_id:07d}",
                    "fir_number": fir_number,
                    "district": district,
                    "crime_type": crime_type,
                    "event_date": current_date.strftime("%Y-%m-%d"),
                    "event_name": event_name,
                    "event_status": status,
                    "assigned_officer": random.choice(OFFICERS),
                    "remarks": (
                        f"{event_name} recorded for FIR "
                        f"{fir_number}."
                    ),
                    "sequence_number": event_index + 1,
                }
            )

            timeline_id += 1

        if (index + 1) % 500 == 0:
            print(
                f"Processed {index + 1:,}/{sample_size:,} FIRs"
            )

    timeline = pd.DataFrame(rows)

    timeline.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8",
    )

    print("\nTimeline dataset generated successfully.")
    print(f"FIRs processed: {sample_size:,}")
    print(f"Timeline events: {len(timeline):,}")
    print(f"Output: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    main()