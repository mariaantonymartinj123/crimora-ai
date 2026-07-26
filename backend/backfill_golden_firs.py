from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

from backend.database import SessionLocal
from backend.models.call_detail_record import CallDetailRecord
from backend.models.cctv_record import CCTVRecord
from backend.models.financial_transaction import FinancialTransaction
from backend.models.investigation_timeline import InvestigationTimeline
from backend.models.vehicle import Vehicle
from backend.models.victim import Victim


GOLDEN_FILE = Path(
    "data/golden_firs/golden_firs.csv"
)


def main() -> None:
    if not GOLDEN_FILE.exists():
        raise FileNotFoundError(
            f"Golden FIR file not found: {GOLDEN_FILE.resolve()}"
        )

    golden_firs = pd.read_csv(
        GOLDEN_FILE,
        low_memory=False,
    )

    db = SessionLocal()

    inserted = {
        "victims": 0,
        "timeline": 0,
        "vehicles": 0,
        "cctv": 0,
        "transactions": 0,
        "cdr": 0,
    }

    try:
        for index, row in golden_firs.iterrows():
            number = index + 1

            fir_number = str(
                row["fir_number"]
            ).strip()

            district = str(
                row["district"]
            ).strip()

            crime_type = str(
                row["crime_type"]
            ).strip()

            base_date = (
                datetime(2025, 1, 1)
                + timedelta(days=index)
            )

            # ------------------------------------------
            # Victim
            # ------------------------------------------

            victim_exists = (
                db.query(Victim)
                .filter(
                    Victim.fir_number
                    == fir_number
                )
                .first()
            )

            if victim_exists is None:
                db.add(
                    Victim(
                        victim_id=(
                            f"GOLD-VIC-{number:05d}"
                        ),
                        victim_name=(
                            f"Golden Victim {number}"
                        ),
                        age=25 + (index % 40),
                        gender=(
                            "Female"
                            if index % 2 == 0
                            else "Male"
                        ),
                        occupation="Private Employee",
                        district=district,
                        fir_number=fir_number,
                        crime_type=crime_type,
                        relationship_to_case=(
                            "Direct Victim"
                        ),
                        injury_level="Minor",
                        victim_status="Alive",
                        vulnerability_type="None",
                        support_status=(
                            "Legal Aid Provided"
                        ),
                        identity_protected=False,
                    )
                )

                inserted["victims"] += 1

            # ------------------------------------------
            # Investigation Timeline
            # ------------------------------------------

            timeline_exists = (
                db.query(
                    InvestigationTimeline
                )
                .filter(
                    InvestigationTimeline.fir_number
                    == fir_number
                )
                .first()
            )

            if timeline_exists is None:
                events = [
                    (
                        "FIR Registered",
                        "Completed",
                    ),
                    (
                        "Crime Scene Visited",
                        "Completed",
                    ),
                    (
                        "Evidence Collected",
                        "Completed",
                    ),
                    (
                        "Investigation Review",
                        "In Progress",
                    ),
                ]

                for sequence, (
                    event_name,
                    event_status,
                ) in enumerate(
                    events,
                    start=1,
                ):
                    db.add(
                        InvestigationTimeline(
                            timeline_id=(
                                f"GOLD-TL-{number:05d}-"
                                f"{sequence}"
                            ),
                            fir_number=fir_number,
                            district=district,
                            crime_type=crime_type,
                            event_date=(
                                base_date
                                + timedelta(
                                    days=sequence - 1
                                )
                            ).date(),
                            event_name=event_name,
                            event_status=event_status,
                            assigned_officer=(
                                "Inspector Demo Officer"
                            ),
                            remarks=(
                                f"{event_name} recorded "
                                f"for {fir_number}."
                            ),
                            sequence_number=sequence,
                        )
                    )

                    inserted["timeline"] += 1

            # ------------------------------------------
            # Vehicle
            # ------------------------------------------

            vehicle_exists = (
                db.query(Vehicle)
                .filter(
                    Vehicle.fir_number
                    == fir_number
                )
                .first()
            )

            if vehicle_exists is None:
                registration = (
                    f"KA{(index % 30) + 1:02d}"
                    f"GD{number:04d}"
                )

                db.add(
                    Vehicle(
                        vehicle_id=(
                            f"GOLD-VEH-{number:05d}"
                        ),
                        fir_number=fir_number,
                        district=district,
                        crime_type=crime_type,
                        registration_number=(
                            registration
                        ),
                        vehicle_type="Car",
                        manufacturer="Tata",
                        model="Nexon",
                        color="White",
                        manufacturing_year=2022,
                        owner_name=(
                            f"Golden Owner {number}"
                        ),
                        chassis_number=(
                            f"GOLDCHASSIS{number:07d}"
                        ),
                        engine_number=(
                            f"GOLDENGINE{number:06d}"
                        ),
                        involvement_type=(
                            "Found near crime scene"
                        ),
                        vehicle_status="Suspected",
                        insurance_valid=True,
                        gps_available=True,
                        vehicle_image_path=(
                            "data/vehicles/images/"
                            f"GOLD-VEH-{number:05d}.jpg"
                        ),
                    )
                )

                inserted["vehicles"] += 1

            # ------------------------------------------
            # CCTV
            # ------------------------------------------

            cctv_exists = (
                db.query(CCTVRecord)
                .filter(
                    CCTVRecord.fir_number
                    == fir_number
                )
                .first()
            )

            if cctv_exists is None:
                cctv_id = (
                    f"GOLD-CCTV-{number:05d}"
                )

                db.add(
                    CCTVRecord(
                        cctv_id=cctv_id,
                        fir_number=fir_number,
                        district=district,
                        crime_type=crime_type,
                        camera_type=(
                            "Traffic Camera"
                        ),
                        camera_location=(
                            f"Main Junction, {district}"
                        ),
                        captured_at=base_date,
                        detection_type=(
                            "Number Plate Detected"
                        ),
                        confidence_score=92.5,
                        face_detected=False,
                        vehicle_detected=True,
                        number_plate_detected=True,
                        evidence_status="Matched",
                        footage_path=(
                            "data/cctv/footage/"
                            f"{cctv_id}.mp4"
                        ),
                        snapshot_path=(
                            "data/cctv/snapshots/"
                            f"{cctv_id}.jpg"
                        ),
                        remarks=(
                            "Golden demo CCTV evidence."
                        ),
                    )
                )

                inserted["cctv"] += 1

            # ------------------------------------------
            # Financial Transactions
            # ------------------------------------------

            transaction_exists = (
                db.query(
                    FinancialTransaction
                )
                .filter(
                    FinancialTransaction.fir_number
                    == fir_number
                )
                .first()
            )

            if transaction_exists is None:
                for transaction_number in range(
                    1,
                    3,
                ):
                    suspicious = (
                        transaction_number == 2
                    )

                    db.add(
                        FinancialTransaction(
                            transaction_id=(
                                f"GOLD-TXN-{number:05d}-"
                                f"{transaction_number}"
                            ),
                            fir_number=fir_number,
                            district=district,
                            crime_type=crime_type,
                            transaction_time=(
                                base_date
                                + timedelta(
                                    hours=transaction_number
                                )
                            ),
                            transaction_type=(
                                "UPI Transfer"
                            ),
                            amount=(
                                125000.0
                                if suspicious
                                else 15000.0
                            ),
                            currency="INR",
                            sender_name=(
                                f"Golden Sender {number}"
                            ),
                            sender_account=(
                                f"700000{number:06d}"
                                f"{transaction_number}"
                            ),
                            sender_upi_id=(
                                f"goldensender{number}"
                                f"@upi"
                            ),
                            sender_bank=(
                                "State Bank of India"
                            ),
                            receiver_name=(
                                f"Golden Receiver {number}"
                            ),
                            receiver_account=(
                                f"800000{number:06d}"
                                f"{transaction_number}"
                            ),
                            receiver_upi_id=(
                                f"goldenreceiver{number}"
                                f"@upi"
                            ),
                            receiver_bank="Canara Bank",
                            transaction_status=(
                                "Flagged"
                                if suspicious
                                else "Completed"
                            ),
                            risk_level=(
                                "Critical"
                                if suspicious
                                else "Low"
                            ),
                            is_suspicious=suspicious,
                            remarks=(
                                "Golden demo transaction."
                            ),
                        )
                    )

                    inserted[
                        "transactions"
                    ] += 1

            # ------------------------------------------
            # CDR
            # ------------------------------------------

            cdr_exists = (
                db.query(CallDetailRecord)
                .filter(
                    CallDetailRecord.fir_number
                    == fir_number
                )
                .first()
            )

            if cdr_exists is None:
                caller_number = (
                    f"+9190{number:08d}"
                )

                for call_number in range(
                    1,
                    4,
                ):
                    suspicious = call_number == 3

                    db.add(
                        CallDetailRecord(
                            call_id=(
                                f"GOLD-CDR-{number:05d}-"
                                f"{call_number}"
                            ),
                            fir_number=fir_number,
                            district=district,
                            crime_type=crime_type,
                            call_time=(
                                base_date
                                + timedelta(
                                    minutes=call_number * 15
                                )
                            ),
                            caller_name=(
                                f"Golden Caller {number}"
                            ),
                            caller_number=caller_number,
                            receiver_name=(
                                f"Golden Contact "
                                f"{call_number}"
                            ),
                            receiver_number=(
                                f"+9180{number:06d}"
                                f"{call_number:02d}"
                            ),
                            call_type="Outgoing",
                            duration_seconds=(
                                900
                                if suspicious
                                else 120
                            ),
                            network_provider="Jio",
                            tower_location=(
                                f"{district} Tower 1"
                            ),
                            imei_number=(
                                f"86{number:011d}"
                                f"{call_number:02d}"
                            )[:15],
                            is_frequent_contact=(
                                suspicious
                            ),
                            location_match=suspicious,
                            risk_level=(
                                "Critical"
                                if suspicious
                                else "Medium"
                            ),
                            is_suspicious=suspicious,
                            remarks=(
                                "Golden demo call record."
                            ),
                        )
                    )

                    inserted["cdr"] += 1

            if number % 10 == 0:
                db.commit()

                print(
                    f"Processed {number}/"
                    f"{len(golden_firs)} golden FIRs"
                )

        db.commit()

        print(
            "\nGolden FIR backfill completed."
        )

        for module, count in inserted.items():
            print(
                f"{module}: {count:,} inserted"
            )

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()