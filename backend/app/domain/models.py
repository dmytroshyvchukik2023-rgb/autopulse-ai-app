"""Доменні моделі. Не залежать ні від FastAPI, ні від scikit-learn, ні від HTTP."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SymptomInput:
    """Вхідні дані сценарію діагностики."""

    make: str
    year: int
    mileage_km: int
    description: str
    warning_light: bool = False


@dataclass(frozen=True)
class Prediction:
    """Результат роботи класифікатора системи автомобіля."""

    system: str
    confidence: float
    source: str = "model"


@dataclass(frozen=True)
class ValueRange:
    min: float
    max: float


@dataclass(frozen=True)
class Diagnosis:
    """Повний результат сценарію діагностики."""

    system: str
    system_ua: str
    confidence: float
    urgency: str
    advice: str
    cost_uah: ValueRange
    duration_hours: ValueRange
    disclaimer: str
    source: str = "model"
