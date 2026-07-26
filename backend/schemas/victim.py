from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class VictimBase(BaseModel):
    victim_id: str
    victim_name: str
    age: int
    gender: str
    occupation: str | None = None
    district: str
    fir_number: str
    crime_type: str
    relationship_to_case: str | None = None
    injury_level: str | None = None
    victim_status: str | None = None
    vulnerability_type: str | None = None
    support_status: str | None = None
    identity_protected: bool = False


class VictimResponse(VictimBase):
    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


class VictimSearchResponse(BaseModel):
    total: int
    records: list[VictimResponse]


class VictimSummaryResponse(BaseModel):
    total_victims: int
    child_victims: int
    senior_citizens: int
    female_victims: int
    male_victims: int
    protected_identities: int
    deceased_victims: int
    severe_injury_cases: int


class VictimFilterRequest(BaseModel):
    district: str | None = None
    crime_type: str | None = None
    gender: str | None = None

    minimum_age: int | None = Field(
        default=None,
        ge=0,
        le=110,
    )

    maximum_age: int | None = Field(
        default=None,
        ge=0,
        le=110,
    )

    injury_level: str | None = None
    victim_status: str | None = None
    vulnerability_type: str | None = None
    identity_protected: bool | None = None

    limit: int = Field(
        default=50,
        ge=1,
        le=500,
    )