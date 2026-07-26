from typing import List, Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=2,
        max_length=1000,
    )

    session_id: str = Field(
        default="default-session",
        max_length=100,
    )

    language: Literal["en", "kn"] = "en"


class ChatSource(BaseModel):
    id: int
    fir_number: str
    crime_type: str
    district: str
    location: str
    investigation_status: str


class ChatResponse(BaseModel):
    question: str
    corrected_question: str
    answer: str
    sources: List[ChatSource]
    records_found: int
    session_id: str
    domain_allowed: bool
    language: str