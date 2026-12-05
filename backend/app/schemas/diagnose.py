"""Pydantic-схеми HTTP-рівня. Відокремлені від доменних моделей.

Схеми описують формат запиту й відповіді та виконують перевірку вхідних меж.
Перетворення у доменні моделі та назад — функції `to_domain` і `from_domain`.
"""

from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

from app.domain.models import Diagnosis, SymptomInput


class DiagnoseRequest(BaseModel):
    make: str = Field(..., min_length=2, max_length=40)
    year: int = Field(..., ge=1980, le=2026)
    mileage_km: int = Field(..., ge=0, le=1_500_000)
    description: str
    warning_light: bool = False

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str) -> str:
        if not value or len(value.strip()) < 5:
            raise ValueError(
                "Description must contain at least 5 characters after stripping whitespace."
            )
        return value

    def to_domain(self) -> SymptomInput:
        return SymptomInput(
            make=self.make,
            year=self.year,
            mileage_km=self.mileage_km,
            description=self.description,
            warning_light=self.warning_light,
        )


class RangeValue(BaseModel):
    min: float
    max: float


class AlternativeSystemSchema(BaseModel):
    system: str
    system_ua: str
    confidence: float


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
    source: Optional[str] = None
    confident: bool = True
    alternatives: list[AlternativeSystemSchema] = []

    @classmethod
    def from_domain(
        cls,
        diagnosis: Diagnosis,
        request_id: str | None = None,
        diagnosed_at: str | None = None,
    ) -> "DiagnoseResponse":
        return cls(
            system=diagnosis.system,
            system_ua=diagnosis.system_ua,
            confidence=diagnosis.confidence,
            urgency=diagnosis.urgency,
            advice=diagnosis.advice,
            cost_uah=RangeValue(min=diagnosis.cost_uah.min, max=diagnosis.cost_uah.max),
            duration_hours=RangeValue(
                min=diagnosis.duration_hours.min, max=diagnosis.duration_hours.max
            ),
            disclaimer=diagnosis.disclaimer,
            request_id=request_id,
            diagnosed_at=diagnosed_at,
            source=diagnosis.source,
            confident=diagnosis.confident,
            alternatives=[
                AlternativeSystemSchema(
                    system=item.system,
                    system_ua=item.system_ua,
                    confidence=item.confidence,
                )
                for item in diagnosis.alternatives
            ],
        )


class HealthResponse(BaseModel):
    status: str
    service: str
    classifier: str
