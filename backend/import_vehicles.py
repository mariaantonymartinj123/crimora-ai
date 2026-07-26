from pathlib import Path

import pandas as pd
from sqlalchemy.exc import SQLAlchemyError

from backend.database import Base, SessionLocal, engine
from backend.models.vehicle import Vehicle


CSV_FILE = Path("data/vehicles/vehicles.csv")
BATCH_SIZE = 500


def clean_text(value, default: str = "") -> str:
    if pd.isna(value):
        return default

    text = str(value).strip()
    return text or default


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


def row_to_vehicle(row: pd.Series) -> Vehicle:
    return Vehicle(
        vehicle_id=clean_text(
            row.get("vehicle_id")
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
        registration_number=clean_text(
            row.get("registration_number")
        ),
        vehicle_type=clean_text(
            row.get("vehicle_type"),
            "Unknown",
        ),
        manufacturer=clean_text(
            row.get("manufacturer"),
            "Unknown",
        ),
        model=clean_text(
            row.get("model"),
            "Unknown",
        ),
        color=clean_text(
            row.get("color"),
            "Unknown",
        ),
        manufacturing_year=clean_integer(
            row.get("manufacturing_year")
        ),
        owner_name=clean_text(
            row.get("owner_name"),
            "Unknown",
        ),
        chassis_number=clean_text(
            row.get("chassis_number")
        ),
        engine_number=clean_text(
            row.get("engine_number")
        ),
        involvement_type=clean_text(
            row.get("involvement_type"),
            "Unknown",
        ),
        vehicle_status=clean_text(
            row.get("vehicle_status"),
            "Unknown",
        ),
        insurance_valid=clean_boolean(
            row.get("insurance_valid")
        ),
        gps_available=clean_boolean(
            row.get("gps_available")
        ),
        vehicle_image_path=clean_text(
            row.get("vehicle_image_path")
        ),
    )


def main() -> None:
    print("Starting vehicle data import...")

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"Vehicle CSV not found: {CSV_FILE.resolve()}"
        )

    Base.metadata.create_all(bind=engine)

    dataframe = pd.read_csv(
        CSV_FILE,
        low_memory=False,
        encoding_errors="ignore",
    )

    required_columns = {
        "vehicle_id",
        "fir_number",
        "registration_number",
        "vehicle_type",
        "manufacturer",
        "model",
        "chassis_number",
        "engine_number",
    }

    missing_columns = required_columns - set(
        dataframe.columns
    )

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(sorted(missing_columns))
        )

    dataframe = dataframe.drop_duplicates(
        subset=["vehicle_id"]
    ).reset_index(drop=True)

    db = SessionLocal()

    inserted = 0
    skipped = 0

    try:
        existing_ids = {
            value
            for (value,) in db.query(
                Vehicle.vehicle_id
            ).all()
        }

        pending_records: list[Vehicle] = []

        for _, row in dataframe.iterrows():
            vehicle_id = clean_text(
                row.get("vehicle_id")
            )

            fir_number = clean_text(
                row.get("fir_number")
            )

            registration_number = clean_text(
                row.get("registration_number")
            )

            if (
                not vehicle_id
                or not fir_number
                or not registration_number
            ):
                skipped += 1
                continue

            if vehicle_id in existing_ids:
                skipped += 1
                continue

            pending_records.append(
                row_to_vehicle(row)
            )

            existing_ids.add(vehicle_id)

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
            Vehicle
        ).count()

        print(
            "\nVehicle data import completed."
        )
        print(
            f"Inserted records: {inserted:,}"
        )
        print(
            f"Skipped records: {skipped:,}"
        )
        print(
            f"Total vehicles in database: {total_records:,}"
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
    main()