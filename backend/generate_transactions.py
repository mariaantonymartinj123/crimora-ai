from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd


SOURCE_FILE = Path(
    "data/crime_dataset/crime_dataset_india.csv"
)

OUTPUT_FILE = Path(
    "data/transactions/financial_transactions.csv"
)

TARGET_FIRS = 3000
RANDOM_SEED = 52


TRANSACTION_TYPES = [
    "UPI Transfer",
    "Bank Transfer",
    "ATM Withdrawal",
    "Cash Deposit",
    "Card Payment",
    "Wallet Transfer",
]

TRANSACTION_STATUS = [
    "Completed",
    "Flagged",
    "Reversed",
    "Pending Review",
]

RISK_LEVELS = [
    "Low",
    "Medium",
    "High",
    "Critical",
]

BANKS = [
    "State Bank of India",
    "HDFC Bank",
    "ICICI Bank",
    "Axis Bank",
    "Canara Bank",
    "Bank of Baroda",
    "Kotak Mahindra Bank",
]

FIRST_NAMES = [
    "Arun",
    "Ravi",
    "Suresh",
    "Kiran",
    "Manoj",
    "Rahul",
    "Vijay",
    "Anitha",
    "Kavya",
    "Priya",
    "Divya",
    "Nandini",
]

LAST_NAMES = [
    "Kumar",
    "Rao",
    "Gowda",
    "Shetty",
    "Reddy",
    "Naik",
    "Singh",
    "Sharma",
    "Verma",
    "Patel",
]


def clean_text(value, default: str = "Unknown") -> str:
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
        return datetime(2025, 1, 1) + timedelta(
            days=random.randint(0, 500)
        )

    return parsed.to_pydatetime()


def generate_account_number() -> str:
    return "".join(
        random.choices(
            "0123456789",
            k=12,
        )
    )


def generate_upi_id(name: str) -> str:
    username = (
        name.lower()
        .replace(" ", "")
    )

    return (
        f"{username}{random.randint(10, 9999)}"
        f"@{random.choice(['oksbi', 'okhdfcbank', 'okaxis', 'upi'])}"
    )


def generate_name() -> str:
    return (
        f"{random.choice(FIRST_NAMES)} "
        f"{random.choice(LAST_NAMES)}"
    )


def calculate_risk(
    amount: float,
    status: str,
) -> str:
    if status == "Flagged" and amount >= 100000:
        return "Critical"

    if status == "Flagged" or amount >= 75000:
        return "High"

    if amount >= 25000:
        return "Medium"

    return "Low"


def main() -> None:
    random.seed(RANDOM_SEED)

    print("Generating financial transaction dataset...")

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Source file not found: {SOURCE_FILE.resolve()}"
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

    sampled = crimes.sample(
        n=sample_size,
        random_state=RANDOM_SEED,
    ).reset_index(drop=True)

    rows = []
    transaction_id = 1

    for index, crime in sampled.iterrows():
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

        incident_date = parse_date(
            crime.get("Date of Occurrence")
            or crime.get("Date Reported")
        )

        transaction_count = random.choices(
            [1, 2, 3, 4],
            weights=[50, 30, 15, 5],
            k=1,
        )[0]

        for _ in range(transaction_count):
            sender_name = generate_name()
            receiver_name = generate_name()

            transaction_type = random.choice(
                TRANSACTION_TYPES
            )

            amount = round(
                random.uniform(500, 250000),
                2,
            )

            status = random.choices(
                TRANSACTION_STATUS,
                weights=[65, 18, 7, 10],
                k=1,
            )[0]

            transaction_time = (
                incident_date
                + timedelta(
                    hours=random.randint(-72, 168),
                    minutes=random.randint(0, 59),
                )
            )

            sender_bank = random.choice(BANKS)
            receiver_bank = random.choice(BANKS)

            risk_level = calculate_risk(
                amount=amount,
                status=status,
            )

            rows.append(
                {
                    "transaction_id": (
                        f"TXN-{transaction_id:08d}"
                    ),
                    "fir_number": fir_number,
                    "district": district,
                    "crime_type": crime_type,
                    "transaction_time": (
                        transaction_time.strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )
                    ),
                    "transaction_type": transaction_type,
                    "amount": amount,
                    "currency": "INR",
                    "sender_name": sender_name,
                    "sender_account": (
                        generate_account_number()
                    ),
                    "sender_upi_id": (
                        generate_upi_id(sender_name)
                    ),
                    "sender_bank": sender_bank,
                    "receiver_name": receiver_name,
                    "receiver_account": (
                        generate_account_number()
                    ),
                    "receiver_upi_id": (
                        generate_upi_id(receiver_name)
                    ),
                    "receiver_bank": receiver_bank,
                    "transaction_status": status,
                    "risk_level": risk_level,
                    "is_suspicious": (
                        risk_level in {
                            "High",
                            "Critical",
                        }
                    ),
                    "remarks": (
                        f"{transaction_type} linked to "
                        f"{fir_number}."
                    ),
                }
            )

            transaction_id += 1

        if (index + 1) % 500 == 0:
            print(
                f"Processed {index + 1:,}/"
                f"{sample_size:,} FIRs"
            )

    dataframe = pd.DataFrame(rows)

    dataframe.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8",
    )

    print("\nFinancial transaction dataset generated.")
    print(f"FIRs processed: {sample_size:,}")
    print(f"Transactions: {len(dataframe):,}")
    print(f"Output: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    main()