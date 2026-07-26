from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict


class CrimeBase(BaseModel):
    fir_number: str
    crime_type: str
    description: str
    incident_date: date
    district: str
    police_station: str
    location: str

    latitude: Optional[float] = None
    longitude: Optional[float] = None

    accused_name: Optional[str] = None
    accused_age: Optional[int] = None
    accused_gender: Optional[str] = None

    victim_name: Optional[str] = None
    victim_age: Optional[int] = None
    victim_gender: Optional[str] = None

    ipc_bns_sections: Optional[str] = None
    investigation_status: str = "Under Investigation"
    evidence: Optional[str] = None
    modus_operandi: Optional[str] = None


class CrimeCreate(CrimeBase):
    pass


class CrimeUpdate(BaseModel):
    crime_type: Optional[str] = None
    description: Optional[str] = None
    incident_date: Optional[date] = None
    district: Optional[str] = None
    police_station: Optional[str] = None
    location: Optional[str] = None

    latitude: Optional[float] = None
    longitude: Optional[float] = None

    accused_name: Optional[str] = None
    accused_age: Optional[int] = None
    accused_gender: Optional[str] = None

    victim_name: Optional[str] = None
    victim_age: Optional[int] = None
    victim_gender: Optional[str] = None

    ipc_bns_sections: Optional[str] = None
    investigation_status: Optional[str] = None
    evidence: Optional[str] = None
    modus_operandi: Optional[str] = None


class CrimeResponse(CrimeBase):
    id: int

    model_config = ConfigDict(from_attributes=True)