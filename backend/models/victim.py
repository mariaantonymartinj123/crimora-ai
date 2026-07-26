from sqlalchemy import Boolean, Column, Integer, String

from backend.database import Base


class Victim(Base):
    """
    Victim intelligence record linked to an FIR.
    """

    __tablename__ = "victims"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )

    victim_id = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
    )

    victim_name = Column(
        String(150),
        nullable=False,
        index=True,
    )

    age = Column(
        Integer,
        nullable=False,
        index=True,
    )

    gender = Column(
        String(30),
        nullable=False,
        index=True,
    )

    occupation = Column(
        String(100),
        nullable=True,
    )

    district = Column(
        String(100),
        nullable=False,
        index=True,
    )

    fir_number = Column(
        String(50),
        nullable=False,
        index=True,
    )

    crime_type = Column(
        String(150),
        nullable=False,
        index=True,
    )

    relationship_to_case = Column(
        String(100),
        nullable=True,
    )

    injury_level = Column(
        String(50),
        nullable=True,
        index=True,
    )

    victim_status = Column(
        String(50),
        nullable=True,
        index=True,
    )

    vulnerability_type = Column(
        String(100),
        nullable=True,
        index=True,
    )

    support_status = Column(
        String(150),
        nullable=True,
    )

    identity_protected = Column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    def __repr__(self) -> str:
        return (
            f"<Victim("
            f"victim_id='{self.victim_id}', "
            f"fir_number='{self.fir_number}', "
            f"victim_name='{self.victim_name}'"
            f")>"
        )