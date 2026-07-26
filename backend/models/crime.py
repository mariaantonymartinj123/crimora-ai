from sqlalchemy import Column, Date, Float, Integer, String, Text

from backend.database import Base


class Crime(Base):
    __tablename__ = "crimes"

    id = Column(Integer, primary_key=True, index=True)

    fir_number = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
    )

    crime_type = Column(
        String(100),
        nullable=False,
        index=True,
    )

    description = Column(
        Text,
        nullable=False,
    )

    incident_date = Column(
        Date,
        nullable=False,
        index=True,
    )

    district = Column(
        String(100),
        nullable=False,
        index=True,
    )

    police_station = Column(
        String(150),
        nullable=False,
    )

    location = Column(
        String(250),
        nullable=False,
    )

    latitude = Column(
        Float,
        nullable=True,
    )

    longitude = Column(
        Float,
        nullable=True,
    )

    accused_name = Column(
        String(150),
        nullable=True,
        index=True,
    )

    accused_age = Column(
        Integer,
        nullable=True,
    )

    accused_gender = Column(
        String(30),
        nullable=True,
    )

    victim_name = Column(
        String(150),
        nullable=True,
    )

    victim_age = Column(
        Integer,
        nullable=True,
    )

    victim_gender = Column(
        String(30),
        nullable=True,
    )

    ipc_bns_sections = Column(
        String(250),
        nullable=True,
    )

    investigation_status = Column(
        String(100),
        nullable=False,
        default="Under Investigation",
    )

    evidence = Column(
        Text,
        nullable=True,
    )

    modus_operandi = Column(
        Text,
        nullable=True,
    )