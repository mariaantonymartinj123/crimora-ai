from pathlib import Path

import pandas as pd

from backend.database import SessionLocal
from backend.models.cctv_record import CCTVRecord


CSV_FILE = Path("data/cctv/cctv_records.csv")


def main():

    print("Importing CCTV records...")

    if not CSV_FILE.exists():
        raise FileNotFoundError(CSV_FILE)

    df = pd.read_csv(CSV_FILE)

    db = SessionLocal()

    db.query(CCTVRecord).delete()
    db.commit()

    total = len(df)

    for index, row in df.iterrows():

        record = CCTVRecord(

            cctv_id=row["cctv_id"],

            fir_number=row["fir_number"],

            district=row["district"],

            crime_type=row["crime_type"],

            camera_type=row["camera_type"],

            camera_location=row["camera_location"],

            captured_at=pd.to_datetime(
                row["captured_at"]
            ),

            detection_type=row["detection_type"],

            confidence_score=float(
                row["confidence_score"]
            ),

            face_detected=bool(
                row["face_detected"]
            ),

            vehicle_detected=bool(
                row["vehicle_detected"]
            ),

            number_plate_detected=bool(
                row["number_plate_detected"]
            ),

            evidence_status=row["evidence_status"],

            footage_path=row["footage_path"],

            snapshot_path=row["snapshot_path"],

            remarks=row["remarks"],

        )

        db.add(record)

        if index % 500 == 0:
            db.commit()
            print(
                f"{index}/{total}"
            )

    db.commit()

    db.close()

    print(
        f"\nImported {total} CCTV records successfully."
    )


if __name__ == "__main__":
    main()