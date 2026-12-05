"""Прикладний сценарій діагностики.

Не знає про FastAPI, HTTP, scikit-learn і JSON-файли. Усі зовнішні залежності
приходять ззовні через конструктор (constructor injection), тому сервіс
повністю тестується з fake-реалізаціями.
"""

from app.domain.errors import InvalidSymptomDescription
from app.domain.interfaces import KnowledgeBase, SystemClassifier
from app.domain.models import Diagnosis, SymptomInput, ValueRange
from app.services.estimation import calculate_urgency, estimate_cost

MIN_DESCRIPTION_LENGTH = 5

DISCLAIMER = (
    "Увага! Усі розрахунки та оцінки є орієнтовними. "
    "Остаточна вартість та тривалість ремонту визначається "
    "після фізичної діагностики на СТО."
)


class DiagnosisService:
    """Єдина точка, де складається повний результат діагностики."""

    def __init__(
        self,
        classifier: SystemClassifier,
        knowledge_base: KnowledgeBase,
        current_year: int = 2026,
    ):
        self._classifier = classifier
        self._knowledge_base = knowledge_base
        self._current_year = current_year

    def diagnose(self, data: SymptomInput) -> Diagnosis:
        description = (data.description or "").strip()
        if len(description) < MIN_DESCRIPTION_LENGTH:
            raise InvalidSymptomDescription()

        prediction = self._classifier.predict(description)
        entry = self._knowledge_base.get(prediction.system)

        urgency, advice = calculate_urgency(
            description=description,
            warning_light=data.warning_light,
            default_advice=entry["default_advice"],
        )

        cost = estimate_cost(entry["cost_uah"], data.year, self._current_year)
        duration = ValueRange(
            min=float(entry["duration_hours"]["min"]),
            max=float(entry["duration_hours"]["max"]),
        )

        return Diagnosis(
            system=entry["system"],
            system_ua=entry["system_ua"],
            confidence=prediction.confidence,
            urgency=urgency,
            advice=advice,
            cost_uah=cost,
            duration_hours=duration,
            disclaimer=DISCLAIMER,
            source=prediction.source,
        )
