from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
from sqlalchemy.exc import SQLAlchemyError

from backend.database import Base, SessionLocal, engine
from backend.models.financial_transaction import FinancialTransaction


CSV_FILE = Path(
    "data/transactions/financial_transactions.csv"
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


def clean_float(
    value,
    default: float = 0.0,
) -> float:
    try:
        return float(value)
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


def row_to_transaction(
    row: pd.Series,
) -> FinancialTransaction:
    return FinancialTransaction(
        transaction_id=clean_text(
            row.get("transaction_id")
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
        transaction_time=clean_datetime(
            row.get("transaction_time")
        ),
        transaction_type=clean_text(
            row.get("transaction_type"),
            "Unknown",
        ),
        amount=clean_float(
            row.get("amount")
        ),
        currency=clean_text(
            row.get("currency"),
            "INR",
        ),
        sender_name=clean_text(
            row.get("sender_name"),
            "Unknown",
        ),
        sender_account=clean_text(
            row.get("sender_account")
        ),
        sender_upi_id=clean_text(
            row.get("sender_upi_id")
        ),
        sender_bank=clean_text(
            row.get("sender_bank"),
            "Unknown",
        ),
        receiver_name=clean_text(
            row.get("receiver_name"),
            "Unknown",
        ),
        receiver_account=clean_text(
            row.get("receiver_account")
        ),
        receiver_upi_id=clean_text(
            row.get("receiver_upi_id")
        ),
        receiver_bank=clean_text(
            row.get("receiver_bank"),
            "Unknown",
        ),
        transaction_status=clean_text(
            row.get("transaction_status"),
            "Unknown",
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
        "Starting financial transaction import..."
    )

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"Transaction CSV not found: "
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
        "transaction_id",
        "fir_number",
        "transaction_time",
        "transaction_type",
        "amount",
        "sender_account",
        "receiver_account",
        "transaction_status",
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
        subset=["transaction_id"]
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
                FinancialTransaction.transaction_id
            ).all()
        }

        pending_records: list[
            FinancialTransaction
        ] = []

        for _, row in dataframe.iterrows():
            transaction_id = clean_text(
                row.get("transaction_id")
            )

            fir_number = clean_text(
                row.get("fir_number")
            )

            if (
                not transaction_id
                or not fir_number
            ):
                skipped += 1
                continue

            if transaction_id in existing_ids:
                skipped += 1
                continue

            pending_records.append(
                row_to_transaction(row)
            )

            existing_ids.add(
                transaction_id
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
            FinancialTransaction
        ).count()

        print(
            "\nFinancial transaction import completed."
        )
        print(
            f"Inserted records: {inserted:,}"
        )
        print(
            f"Skipped records: {skipped:,}"
        )
        print(
            f"Total transactions in database: "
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