from typing import Optional

from pydantic import BaseModel, ConfigDict


class CriminalHistoryResponse(BaseModel):
    id: int
    criminal_id: str
    criminal_name: str

    age: Optional[int] = None
    gender: Optional[str] = None
    home_district: Optional[str] = None

    fir_number: str
    crime_type: Optional[str] = None
    district: Optional[str] = None
    incident_date: Optional[str] = None
    arrest_date: Optional[str] = None
    arrest_status: Optional[str] = None
    case_outcome: Optional[str] = None
    modus_operandi: Optional[str] = None

    violent_flag: Optional[int] = None
    serious_flag: Optional[int] = None

    total_cases: Optional[int] = None
    convictions: Optional[int] = None
    violent_cases: Optional[int] = None
    serious_cases: Optional[int] = None

    risk_score: Optional[int] = None
    risk_level: Optional[str] = None

    model_config = ConfigDict(
        from_attributes=True
    )