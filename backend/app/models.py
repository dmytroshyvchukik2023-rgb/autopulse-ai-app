from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator


class DiagnoseRequest(BaseModel):
    make: str = Field(..., min_length=2, max_length=40)
    year: int = Field(..., ge=1980, le=2026)
    mileage_km: int = Field(..., ge=0, le=1500000)
    description: str
    warning_light: bool = False

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: str) -> str:
        if not v or len(v.strip()) < 5:
            raise ValueError("Description must contain at least 5 characters after stripping whitespace.")
        return v


class RangeValue(BaseModel):
    min: float
    max: float


class DiagnoseResponse(BaseModel):
    system: str
    system_ua: str
    confidence: float
    urgency: Literal["green", "yellow", "red"]
    advice: str
    cost_uah: RangeValue
    duration_hours: RangeValue
    disclaimer: str
    request_id: Optional[str] = None
    diagnosed_at: Optional[str] = None
