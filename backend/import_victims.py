from pathlib import Path

import pandas as pd
from sqlalchemy.exc import SQLAlchemyError

from backend.database import Base, SessionLocal, engine
from backend.models.victim import Victim


CSV_FILE = Path("data/victims/victims.csv")
BATCH_SIZE = 500


def clean_text(value, default: str = "") -> str:
    if pd.isna(value):
        return default

    return str(value).strip()


def clean_integer(value, default: int = 0) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def clean_boolean(value) -> bool:
    if isinstance(value, bool):
        return value

    text = clean_text(value).lower()

    return text in {
        "1",
        "true",
        "yes",
        "y",
    }


def row_to_victim(row: pd.Series) -> Victim:
    return Victim(
        victim_id=clean_text(row.get("victim_id")),
        victim_name=clean_text(
            row.get("victim_name"),
            "Unknown",
        ),
        age=clean_integer(row.get("age")),
        gender=clean_text(
            row.get("gender"),
            "Unknown",
        ),
        occupation=clean_text(
            row.get("occupation"),
            "Unknown",
        ),
        district=clean_text(
            row.get("district"),
            "Unknown",
        ),
        fir_number=clean_text(
            row.get("fir_number"),
        ),
        crime_type=clean_text(
            row.get("crime_type"),
            "Unknown",
        ),
        relationship_to_case=clean_text(
            row.get("relationship_to_case"),
            "Unknown",
        ),
        injury_level=clean_text(
            row.get("injury_level"),
            "Unknown",
        ),
        victim_status=clean_text(
            row.get("victim_status"),
            "Unknown",
        ),
        vulnerability_type=clean_text(
            row.get("vulnerability_type"),
            "None",
        ),
        support_status=clean_text(
            row.get("support_status"),
            "Not Required",
        ),
        identity_protected=clean_boolean(
            row.get("identity_protected")
        ),
    )


def main() -> None:
    print("Starting victim data import...")

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"Victim CSV not found: {CSV_FILE.resolve()}"
        )

    Base.metadata.create_all(bind=engine)

    dataframe = pd.read_csv(
        CSV_FILE,
        low_memory=False,
        encoding_errors="ignore",
    )

    required_columns = {
        "victim_id",
        "victim_name",
        "age",
        "gender",
        "district",
        "fir_number",
        "crime_type",
    }

    missing_columns = required_columns - set(
        dataframe.columns
    )

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(
                sorted(missing_columns)
            )
        )

    dataframe = dataframe.drop_duplicates(
        subset=["victim_id"]
    ).reset_index(drop=True)

    db = SessionLocal()

    inserted = 0
    skipped = 0

    try:
        existing_ids = {
            value
            for (value,) in db.query(
                Victim.victim_id
            ).all()
        }

        pending_records: list[Victim] = []

        for index, row in dataframe.iterrows():
            victim_id = clean_text(
                row.get("victim_id")
            )

            fir_number = clean_text(
                row.get("fir_number")
            )

            if not victim_id or not fir_number:
                skipped += 1
                continue

            if victim_id in existing_ids:
                skipped += 1
                continue

            pending_records.append(
                row_to_victim(row)
            )

            existing_ids.add(victim_id)

            if len(pending_records) >= BATCH_SIZE:
                db.bulk_save_objects(
                    pending_records
                )
                db.commit()

                inserted += len(
                    pending_records
                )

                print(
                    f"Imported {inserted:,} records..."
                )

                pending_records.clear()

        if pending_records:
            db.bulk_save_objects(
                pending_records
            )
            db.commit()

            inserted += len(
                pending_records
            )

        total_records = db.query(
            Victim
        ).count()

        print(
            "\nVictim data import completed successfully."
        )
        print(
            f"Inserted records: {inserted:,}"
        )
        print(
            f"Skipped records: {skipped:,}"
        )
        print(
            f"Total victims in database: {total_records:,}"
        )

    except SQLAlchemyError as error:
        db.rollback()

        print(
            f"\nDatabase import failed: {error}"
        )

        raise

    finally:
        db.close()


if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print("\nImport stopped by user.")

    except Exception as error:
        print(
            f"\nVictim import failed: {error}"
        )
        raise