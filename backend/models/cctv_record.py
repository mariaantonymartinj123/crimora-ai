from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text

from backend.database import Base


class CCTVRecord(Base):
    __tablename__ = "cctv_records"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )

    cctv_id = Column(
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

    camera_type = Column(
        String(100),
        nullable=False,
        index=True,
    )

    camera_location = Column(
        String(250),
        nullable=False,
        index=True,
    )

    captured_at = Column(
        DateTime,
        nullable=False,
        index=True,
    )

    detection_type = Column(
        String(150),
        nullable=False,
        index=True,
    )

    confidence_score = Column(
        Float,
        nullable=False,
        default=0.0,
    )

    face_detected = Column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    vehicle_detected = Column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    number_plate_detected = Column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    evidence_status = Column(
        String(80),
        nullable=False,
        index=True,
    )

    footage_path = Column(
        String(300),
        nullable=True,
    )

    snapshot_path = Column(
        String(300),
        nullable=True,
    )

    remarks = Column(
        Text,
        nullable=True,
    )

    def __repr__(self) -> str:
        return (
            f"<CCTVRecord("
            f"cctv_id='{self.cctv_id}', "
            f"fir_number='{self.fir_number}', "
            f"detection_type='{self.detection_type}'"
            f")>"
        )