from pathlib import Path

import pandas as pd

from backend.database import Base, SessionLocal, engine
from backend.models.criminal_history import CriminalHistory


CSV_FILE = Path(
    "data/criminal_history/criminal_history.csv"
)


def clean_value(value):
    if pd.isna(value):
        return None

    return value


def main() -> None:
    if not CSV_FILE.exists():
        print(
            f"File not found: {CSV_FILE}"
        )
        return

    print("Creating database table...")

    Base.metadata.create_all(
        bind=engine
    )

    print("Reading criminal-history CSV...")

    dataframe = pd.read_csv(
        CSV_FILE,
        low_memory=False,
    )

    database = SessionLocal()

    try:
        existing_count = (
            database.query(
                CriminalHistory
            ).count()
        )

        if existing_count > 0:
            print(
                "Deleting old criminal-history records..."
            )

            database.query(
                CriminalHistory
            ).delete()

            database.commit()

        records = []

        for index, row in dataframe.iterrows():
            record = CriminalHistory(
                criminal_id=clean_value(
                    row.get("criminal_id")
                ),
                criminal_name=clean_value(
                    row.get("criminal_name")
                ),
                age=clean_value(
                    row.get("age")
                ),
                gender=clean_value(
                    row.get("gender")
                ),
                home_district=clean_value(
                    row.get("home_district")
                ),
                fir_number=clean_value(
                    row.get("fir_number")
                ),
                crime_type=clean_value(
                    row.get("crime_type")
                ),
                district=clean_value(
                    row.get("district")
                ),
                incident_date=clean_value(
                    row.get("incident_date")
                ),
                arrest_date=clean_value(
                    row.get("arrest_date")
                ),
                arrest_status=clean_value(
                    row.get("arrest_status")
                ),
                case_outcome=clean_value(
                    row.get("case_outcome")
                ),
                modus_operandi=clean_value(
                    row.get("modus_operandi")
                ),
                violent_flag=clean_value(
                    row.get("violent_flag")
                ),
                serious_flag=clean_value(
                    row.get("serious_flag")
                ),
                total_cases=clean_value(
                    row.get("total_cases")
                ),
                convictions=clean_value(
                    row.get("convictions")
                ),
                violent_cases=clean_value(
                    row.get("violent_cases")
                ),
                serious_cases=clean_value(
                    row.get("serious_cases")
                ),
                risk_score=clean_value(
                    row.get("risk_score")
                ),
                risk_level=clean_value(
                    row.get("risk_level")
                ),
            )

            records.append(record)

            if len(records) >= 500:
                database.bulk_save_objects(
                    records
                )

                database.commit()

                print(
                    f"Imported {index + 1:,} records..."
                )

                records = []

        if records:
            database.bulk_save_objects(
                records
            )

            database.commit()

        total = (
            database.query(
                CriminalHistory
            ).count()
        )

        print(
            "\nCriminal history imported successfully."
        )

        print(
            f"Total database records: {total:,}"
        )

    except Exception as error:
        database.rollback()

        print(
            "\nImport failed."
        )

        print(
            f"Error: {error}"
        )

        raise

    finally:
        database.close()


if __name__ == "__main__":
    main()