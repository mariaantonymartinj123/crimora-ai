from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy.exc import SQLAlchemyError

from backend.database import Base, SessionLocal, engine
from backend.models.investigation_timeline import InvestigationTimeline


CSV_FILE = Path(
    "data/timeline/investigation_timeline.csv"
)

BATCH_SIZE = 500


def clean_text(
    value,
    default: str = "",
) -> str:
    if pd.isna(value):
        return default

    text = str(value).strip()
    return text or default


def clean_integer(
    value,
    default: int = 0,
) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def clean_date(value):
    parsed = pd.to_datetime(
        value,
        errors="coerce",
    )

    if pd.isna(parsed):
        return datetime(
            2024,
            1,
            1,
        ).date()

    return parsed.date()


def row_to_timeline(
    row: pd.Series,
) -> InvestigationTimeline:
    return InvestigationTimeline(
        timeline_id=clean_text(
            row.get("timeline_id")
        ),
        fir_number=clean_text(
            row.get("fir_number")
        ),
        district=clean_text(
            row.get("district"),
            "Unknown",
        ),
        crime_type=clean_text(
            row.get("crime_type"),
            "Unknown",
        ),
        event_date=clean_date(
            row.get("event_date")
        ),
        event_name=clean_text(
            row.get("event_name"),
            "Unknown Event",
        ),
        event_status=clean_text(
            row.get("event_status"),
            "Unknown",
        ),
        assigned_officer=clean_text(
            row.get("assigned_officer"),
            "Unassigned",
        ),
        remarks=clean_text(
            row.get("remarks")
        ),
        sequence_number=clean_integer(
            row.get("sequence_number"),
            1,
        ),
    )


def main() -> None:
    print(
        "Starting investigation timeline import..."
    )

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"Timeline CSV not found: "
            f"{CSV_FILE.resolve()}"
        )

    Base.metadata.create_all(
        bind=engine
    )

    dataframe = pd.read_csv(
        CSV_FILE,
        low_memory=False,
        encoding_errors="ignore",
    )

    required_columns = {
        "timeline_id",
        "fir_number",
        "district",
        "crime_type",
        "event_date",
        "event_name",
        "event_status",
        "sequence_number",
    }

    missing_columns = (
        required_columns
        - set(dataframe.columns)
    )

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(
                sorted(missing_columns)
            )
        )

    dataframe = dataframe.drop_duplicates(
        subset=["timeline_id"]
    ).reset_index(
        drop=True
    )

    db = SessionLocal()

    inserted = 0
    skipped = 0

    try:
        existing_ids = {
            value
            for (value,) in db.query(
                InvestigationTimeline.timeline_id
            ).all()
        }

        pending_records = []

        for _, row in dataframe.iterrows():
            timeline_id = clean_text(
                row.get("timeline_id")
            )

            fir_number = clean_text(
                row.get("fir_number")
            )

            if (
                not timeline_id
                or not fir_number
            ):
                skipped += 1
                continue

            if timeline_id in existing_ids:
                skipped += 1
                continue

            pending_records.append(
                row_to_timeline(row)
            )

            existing_ids.add(
                timeline_id
            )

            if (
                len(pending_records)
                >= BATCH_SIZE
            ):
                db.bulk_save_objects(
                    pending_records
                )
                db.commit()

                inserted += len(
                    pending_records
                )

                print(
                    f"Imported "
                    f"{inserted:,} records..."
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
            InvestigationTimeline
        ).count()

        print(
            "\nTimeline import completed."
        )
        print(
            f"Inserted records: "
            f"{inserted:,}"
        )
        print(
            f"Skipped records: "
            f"{skipped:,}"
        )
        print(
            f"Total timeline events: "
            f"{total_records:,}"
        )

    except SQLAlchemyError as error:
        db.rollback()

        print(
            f"\nDatabase import failed: "
            f"{error}"
        )

        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()