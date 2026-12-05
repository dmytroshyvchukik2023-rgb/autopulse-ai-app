"""Доменні моделі. Не залежать ні від FastAPI, ні від scikit-learn, ні від HTTP."""

from dataclasses import dataclass, field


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
    """Результат роботи класифікатора системи автомобіля.

    `is_confident` — чи перевищує впевненість заданий поріг.
    `alternatives` — наступні за ймовірністю системи: (код системи, ймовірність).
    """

    system: str
    confidence: float
    source: str = "model"
    is_confident: bool = True
    alternatives: tuple[tuple[str, float], ...] = ()


@dataclass(frozen=True)
class ValueRange:
    min: float
    max: float


@dataclass(frozen=True)
class AlternativeSystem:
    system: str
    system_ua: str
    confidence: float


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
    confident: bool = True
    alternatives: tuple[AlternativeSystem, ...] = field(default_factory=tuple)
