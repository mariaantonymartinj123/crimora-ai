from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
)

from backend.database import Base


class FinancialTransaction(Base):
    __tablename__ = "financial_transactions"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )

    transaction_id = Column(
        String(40),
        unique=True,
        nullable=False,
        index=True,
    )

    fir_number = Column(
        String(50),
        nullable=False,
        index=True,
    )

    district = Column(
        String(100),
        nullable=False,
        index=True,
    )

    crime_type = Column(
        String(150),
        nullable=False,
        index=True,
    )

    transaction_time = Column(
        DateTime,
        nullable=False,
        index=True,
    )

    transaction_type = Column(
        String(100),
        nullable=False,
        index=True,
    )

    amount = Column(
        Float,
        nullable=False,
        index=True,
    )

    currency = Column(
        String(10),
        nullable=False,
        default="INR",
    )

    sender_name = Column(
        String(150),
        nullable=False,
        index=True,
    )

    sender_account = Column(
        String(50),
        nullable=False,
        index=True,
    )

    sender_upi_id = Column(
        String(150),
        nullable=True,
        index=True,
    )

    sender_bank = Column(
        String(150),
        nullable=False,
        index=True,
    )

    receiver_name = Column(
        String(150),
        nullable=False,
        index=True,
    )

    receiver_account = Column(
        String(50),
        nullable=False,
        index=True,
    )

    receiver_upi_id = Column(
        String(150),
        nullable=True,
        index=True,
    )

    receiver_bank = Column(
        String(150),
        nullable=False,
        index=True,
    )

    transaction_status = Column(
        String(80),
        nullable=False,
        index=True,
    )

    risk_level = Column(
        String(50),
        nullable=False,
        index=True,
    )

    is_suspicious = Column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    remarks = Column(
        Text,
        nullable=True,
    )

    def __repr__(self) -> str:
        return (
            f"<FinancialTransaction("
            f"transaction_id='{self.transaction_id}', "
            f"fir_number='{self.fir_number}', "
            f"amount={self.amount}"
            f")>"
        )