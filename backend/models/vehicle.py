from sqlalchemy import Boolean, Column, Integer, String

from backend.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )

    vehicle_id = Column(
        String(30),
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

    registration_number = Column(
        String(30),
        unique=True,
        nullable=False,
        index=True,
    )

    vehicle_type = Column(
        String(80),
        nullable=False,
        index=True,
    )

    manufacturer = Column(
        String(100),
        nullable=False,
    )

    model = Column(
        String(100),
        nullable=False,
    )

    color = Column(
        String(50),
        nullable=False,
        index=True,
    )

    manufacturing_year = Column(
        Integer,
        nullable=False,
    )

    owner_name = Column(
        String(150),
        nullable=False,
        index=True,
    )

    chassis_number = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )

    engine_number = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )

    involvement_type = Column(
        String(150),
        nullable=False,
        index=True,
    )

    vehicle_status = Column(
        String(80),
        nullable=False,
        index=True,
    )

    insurance_valid = Column(
        Boolean,
        nullable=False,
        default=False,
    )

    gps_available = Column(
        Boolean,
        nullable=False,
        default=False,
    )

    vehicle_image_path = Column(
        String(300),
        nullable=True,
    )

    def __repr__(self) -> str:
        return (
            f"<Vehicle("
            f"vehicle_id='{self.vehicle_id}', "
            f"registration_number='{self.registration_number}', "
            f"fir_number='{self.fir_number}'"
            f")>"
        )