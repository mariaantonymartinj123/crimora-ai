from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy.exc import SQLAlchemyError

from backend.database import Base, SessionLocal, engine
from backend.models.call_detail_record import CallDetailRecord


CSV_FILE = Path(
    "data/cdr/call_detail_records.csv"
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


def clean_datetime(value) -> datetime:
    parsed = pd.to_datetime(
        value,
        errors="coerce",
    )

    if pd.isna(parsed):
        return datetime(
            2025,
            1,
            1,
        )

    return parsed.to_pydatetime()


def row_to_cdr(
    row: pd.Series,
) -> CallDetailRecord:
    return CallDetailRecord(
        call_id=clean_text(
            row.get("call_id")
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
        call_time=clean_datetime(
            row.get("call_time")
        ),
        caller_name=clean_text(
            row.get("caller_name"),
            "Unknown",
        ),
        caller_number=clean_text(
            row.get("caller_number")
        ),
        receiver_name=clean_text(
            row.get("receiver_name"),
            "Unknown",
        ),
        receiver_number=clean_text(
            row.get("receiver_number")
        ),
        call_type=clean_text(
            row.get("call_type"),
            "Unknown",
        ),
        duration_seconds=clean_integer(
            row.get("duration_seconds")
        ),
        network_provider=clean_text(
            row.get("network_provider"),
            "Unknown",
        ),
        tower_location=clean_text(
            row.get("tower_location"),
            "Unknown",
        ),
        imei_number=clean_text(
            row.get("imei_number")
        ),
        is_frequent_contact=clean_boolean(
            row.get("is_frequent_contact")
        ),
        location_match=clean_boolean(
            row.get("location_match")
        ),
        risk_level=clean_text(
            row.get("risk_level"),
            "Low",
        ),
        is_suspicious=clean_boolean(
            row.get("is_suspicious")
        ),
        remarks=clean_text(
            row.get("remarks")
        ),
    )


def main() -> None:
    print(
        "Starting CDR import..."
    )

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"CDR CSV not found: "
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
        "call_id",
        "fir_number",
        "call_time",
        "caller_number",
        "receiver_number",
        "call_type",
        "duration_seconds",
        "network_provider",
        "imei_number",
        "risk_level",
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
        subset=["call_id"]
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
                CallDetailRecord.call_id
            ).all()
        }

        pending_records: list[
            CallDetailRecord
        ] = []

        for _, row in dataframe.iterrows():
            call_id = clean_text(
                row.get("call_id")
            )

            fir_number = clean_text(
                row.get("fir_number")
            )

            caller_number = clean_text(
                row.get("caller_number")
            )

            receiver_number = clean_text(
                row.get("receiver_number")
            )

            if (
                not call_id
                or not fir_number
                or not caller_number
                or not receiver_number
            ):
                skipped += 1
                continue

            if call_id in existing_ids:
                skipped += 1
                continue

            pending_records.append(
                row_to_cdr(row)
            )

            existing_ids.add(
                call_id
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
            CallDetailRecord
        ).count()

        print(
            "\nCDR import completed."
        )
        print(
            f"Inserted records: {inserted:,}"
        )
        print(
            f"Skipped records: {skipped:,}"
        )
        print(
            f"Total CDR records in database: "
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