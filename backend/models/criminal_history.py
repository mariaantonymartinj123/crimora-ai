from sqlalchemy import Column, Integer, String

from backend.database import Base


class CriminalHistory(Base):
    __tablename__ = "criminal_history"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    criminal_id = Column(
        String,
        index=True,
        nullable=False,
    )

    criminal_name = Column(
        String,
        index=True,
        nullable=False,
    )

    age = Column(Integer)

    gender = Column(String)

    home_district = Column(String)

    fir_number = Column(
        String,
        index=True,
        nullable=False,
    )

    crime_type = Column(String)

    district = Column(
        String,
        index=True,
    )

    incident_date = Column(String)

    arrest_date = Column(String)

    arrest_status = Column(String)

    case_outcome = Column(String)

    modus_operandi = Column(String)

    violent_flag = Column(Integer)

    serious_flag = Column(Integer)

    total_cases = Column(Integer)

    convictions = Column(Integer)

    violent_cases = Column(Integer)

    serious_cases = Column(Integer)

    risk_score = Column(Integer)

    risk_level = Column(
        String,
        index=True,
    )