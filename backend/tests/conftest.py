"""Спільні фікстури та fake-реалізації для тестів.

Жоден тест не потребує мережі, реального backend чи scikit-learn.
"""

import pytest

from app.domain.errors import ClassifierUnavailable
from app.domain.models import Prediction
from app.infrastructure.knowledge_base import InMemoryKnowledgeBase

KB_DATA = {
    "brakes": {
        "system": "brakes",
        "system_ua": "Гальмівна система",
        "cost_uah": {"min": 1000, "max": 5000},
        "duration_hours": {"min": 1.0, "max": 4.0},
        "default_advice": "Перевірте гальмівні колодки.",
    },
    "cooling": {
        "system": "cooling",
        "system_ua": "Система охолодження",
        "cost_uah": {"min": 1000, "max": 6000},
        "duration_hours": {"min": 1.0, "max": 3.0},
        "default_advice": "Перевірте систему охолодження.",
    },
}


class FakeClassifier:
    """Повертає заздалегідь задану систему. Повністю детермінований."""

    name = "fake"

    def __init__(
        self,
        system: str = "brakes",
        confidence: float = 0.42,
        is_confident: bool = True,
        alternatives: tuple[tuple[str, float], ...] = (),
    ):
        self._system = system
        self._confidence = confidence
        self._is_confident = is_confident
        self._alternatives = alternatives
        self.calls: list[str] = []

    def predict(self, description: str) -> Prediction:
        self.calls.append(description)
        return Prediction(
            system=self._system,
            confidence=self._confidence,
            is_confident=self._is_confident,
            alternatives=self._alternatives,
        )


class BrokenClassifier:
    """Імітує збій основного AI-компонента."""

    name = "broken"

    def predict(self, description: str) -> Prediction:
        raise RuntimeError("модель недоступна")


class UnavailableClassifier:
    """Імітує контрольовану відмову класифікатора."""

    name = "unavailable"

    def predict(self, description: str) -> Prediction:
        raise ClassifierUnavailable()


@pytest.fixture
def knowledge_base() -> InMemoryKnowledgeBase:
    return InMemoryKnowledgeBase(KB_DATA)


@pytest.fixture
def fake_classifier() -> FakeClassifier:
    return FakeClassifier()
