"""Контрольне розширення Лабораторної роботи №5: fallback-провайдер.

Декоратор над двома реалізаціями SystemClassifier. Якщо основний класифікатор
піднімає помилку, запит обслуговує резервний, а користувач отримує контрольовану
відповідь замість повідомлення про збій. Джерело результату видно в полі `source`.
"""

import logging

from app.domain.interfaces import SystemClassifier
from app.domain.models import Prediction

logger = logging.getLogger(__name__)


class FallbackClassifier:
    """Основний класифікатор із резервним."""

    name = "fallback"

    def __init__(self, primary: SystemClassifier, secondary: SystemClassifier):
        self._primary = primary
        self._secondary = secondary

    def predict(self, description: str) -> Prediction:
        try:
            return self._primary.predict(description)
        except Exception as exc:
            logger.warning(
                "Основний класифікатор %s недоступний, використано резервний %s: %s",
                getattr(self._primary, "name", "primary"),
                getattr(self._secondary, "name", "secondary"),
                exc,
            )
            # Якщо впаде й резервний, помилка підніметься далі
            # і буде перетворена на контрольовану HTTP-відповідь.
            prediction = self._secondary.predict(description)
            return Prediction(
                system=prediction.system,
                confidence=prediction.confidence,
                source="fallback",
                is_confident=prediction.is_confident,
                alternatives=prediction.alternatives,
            )
