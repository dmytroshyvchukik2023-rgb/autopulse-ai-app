"""Контракти зовнішніх залежностей.

Прикладний шар працює тільки з цими інтерфейсами й нічого не знає
про конкретну бібліотеку чи джерело даних.
"""

from typing import Any, Protocol

from app.domain.models import Prediction


class SystemClassifier(Protocol):
    """Визначає ймовірну несправну систему автомобіля за текстовим описом."""

    name: str

    def predict(self, description: str) -> Prediction:
        """Повертає систему та впевненість.

        Піднімає ClassifierUnavailable, якщо передбачення неможливе.
        """
        ...


class KnowledgeBase(Protocol):
    """Довідник діапазонів вартості й часу ремонту по системах автомобіля."""

    def get(self, system: str) -> dict[str, Any]:
        ...
