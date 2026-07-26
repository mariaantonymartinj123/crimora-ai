from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Integer,
    String,
    Text,
)

from backend.database import Base


class CallDetailRecord(Base):
    __tablename__ = "call_detail_records"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )

    call_id = Column(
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

    call_time = Column(
        DateTime,
        nullable=False,
        index=True,
    )

    caller_name = Column(
        String(150),
        nullable=False,
        index=True,
    )

    caller_number = Column(
        String(30),
        nullable=False,
        index=True,
    )

    receiver_name = Column(
        String(150),
        nullable=False,
        index=True,
    )

    receiver_number = Column(
        String(30),
        nullable=False,
        index=True,
    )

    call_type = Column(
        String(40),
        nullable=False,
        index=True,
    )

    duration_seconds = Column(
        Integer,
        nullable=False,
        default=0,
    )

    network_provider = Column(
        String(50),
        nullable=False,
        index=True,
    )

    tower_location = Column(
        String(200),
        nullable=False,
        index=True,
    )

    imei_number = Column(
        String(30),
        nullable=False,
        index=True,
    )

    is_frequent_contact = Column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    location_match = Column(
        Boolean,
        nullable=False,
        default=False,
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
            f"<CallDetailRecord("
            f"call_id='{self.call_id}', "
            f"fir_number='{self.fir_number}', "
            f"caller_number='{self.caller_number}'"
            f")>"
        )