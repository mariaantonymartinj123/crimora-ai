from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

from backend.database import Base, SessionLocal, engine
from backend.models.crime import Crime


DATASET_PATH = Path(
    "data/crime_dataset/crime_dataset_india.csv"
)

# Import 5,000 first for a fast prototype test.
# Change to None later to import all 40,160 records.
IMPORT_LIMIT = 5000

BATCH_SIZE = 500


def clean_text(value):
    """Convert missing pandas values to None."""
    if pd.isna(value):
        return None

    text = str(value).strip()

    if not text:
        return None

    return text


def parse_date(value):
    """Convert dataset date text into a Python date."""
    if pd.isna(value):
        return None

    parsed = pd.to_datetime(
        value,
        dayfirst=True,
        errors="coerce",
    )

    if pd.isna(parsed):
        return None

    return parsed.date()


def normalize_gender(value):
    gender = clean_text(value)

    if not gender:
        return None

    gender = gender.upper()

    gender_mapping = {
        "M": "Male",
        "F": "Female",
        "O": "Other",
    }

    return gender_mapping.get(gender, gender)


def build_description(row):
    crime_description = clean_text(
        row.get("Crime Description")
    ) or "Crime incident"

    crime_domain = clean_text(
        row.get("Crime Domain")
    )

    time_of_occurrence = clean_text(
        row.get("Time of Occurrence")
    )

    parts = [crime_description]

    if crime_domain:
        parts.append(f"Crime domain: {crime_domain}")

    if time_of_occurrence:
        parts.append(
            f"Recorded occurrence time: {time_of_occurrence}"
        )

    return ". ".join(parts)


def build_status(case_closed):
    value = clean_text(case_closed)

    if value and value.lower() == "yes":
        return "Closed"

    return "Under Investigation"


def import_crimes():
    if not DATASET_PATH.exists():
        print(f"Dataset not found: {DATASET_PATH}")
        return

    print("Reading crime dataset...")

    dataframe = pd.read_csv(
        DATASET_PATH,
        low_memory=False,
        encoding_errors="ignore",
    )

    if IMPORT_LIMIT is not None:
        dataframe = dataframe.head(IMPORT_LIMIT)

    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()

    imported = 0
    skipped = 0
    failed = 0

    try:
        for index, row in dataframe.iterrows():
            report_number = clean_text(
                row.get("Report Number")
            )

            if not report_number:
                failed += 1
                continue

            fir_number = (
                f"IND-CRIME-{int(float(report_number)):07d}"
            )

            existing = (
                db.query(Crime)
                .filter(Crime.fir_number == fir_number)
                .first()
            )

            if existing:
                skipped += 1
                continue

            incident_date = parse_date(
                row.get("Date of Occurrence")
            )

            if incident_date is None:
                incident_date = parse_date(
                    row.get("Date Reported")
                )

            if incident_date is None:
                failed += 1
                continue

            city = clean_text(row.get("City")) or "Unknown"

            weapon = clean_text(
                row.get("Weapon Used")
            )

            case_closed_date = parse_date(
                row.get("Date Case Closed")
            )

            evidence_text = None

            if weapon:
                evidence_text = (
                    f"Weapon information recorded: {weapon}"
                )

            if case_closed_date:
                closure_text = (
                    f"Case closure date: "
                    f"{case_closed_date.isoformat()}"
                )

                evidence_text = (
                    f"{evidence_text}. {closure_text}"
                    if evidence_text
                    else closure_text
                )

            crime = Crime(
                fir_number=fir_number,
                crime_type=clean_text(
                    row.get("Crime Description")
                ) or "Unknown Crime",
                description=build_description(row),
                incident_date=incident_date,
                district=city,
                police_station=f"{city} City Police",
                location=city,
                latitude=None,
                longitude=None,
                accused_name=None,
                accused_age=None,
                accused_gender=None,
                victim_name=None,
                victim_age=(
                    int(row["Victim Age"])
                    if not pd.isna(row.get("Victim Age"))
                    else None
                ),
                victim_gender=normalize_gender(
                    row.get("Victim Gender")
                ),
                ipc_bns_sections=(
                    f"Dataset crime code: "
                    f"{clean_text(row.get('Crime Code'))}"
                ),
                investigation_status=build_status(
                    row.get("Case Closed")
                ),
                evidence=evidence_text,
                modus_operandi=None,
            )

            db.add(crime)
            imported += 1

            if imported % BATCH_SIZE == 0:
                db.commit()
                print(
                    f"Imported {imported} records..."
                )

        db.commit()

    except Exception as error:
        db.rollback()
        print(f"Import failed: {error}")
        raise

    finally:
        db.close()

    print("\nImport completed")
    print(f"Imported: {imported}")
    print(f"Skipped duplicates: {skipped}")
    print(f"Failed rows: {failed}")


if __name__ == "__main__":
    import_crimes()