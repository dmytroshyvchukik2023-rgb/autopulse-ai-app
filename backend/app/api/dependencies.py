"""Composition root: саме тут збираються конкретні реалізації.

Решта коду отримує готові об'єкти через FastAPI Depends і не знає,
яка саме реалізація підставлена.
"""

from functools import lru_cache

from app.core.config import settings
from app.domain.interfaces import KnowledgeBase, SystemClassifier
from app.infrastructure.knowledge_base import JsonKnowledgeBase
from app.infrastructure.providers.fallback_classifier import FallbackClassifier
from app.infrastructure.providers.keyword_classifier import KeywordClassifier
from app.services.diagnosis_service import DiagnosisService


@lru_cache(maxsize=1)
def get_classifier() -> SystemClassifier:
    """Створює класифікатор відповідно до конфігурації."""
    if settings.classifier_provider == "keyword":
        return KeywordClassifier()

    # Імпорт усередині функції: scikit-learn не потрібен,
    # якщо обрано легкий провайдер.
    from app.infrastructure.providers.sklearn_classifier import SklearnClassifier

    primary = SklearnClassifier(confidence_threshold=settings.confidence_threshold)
    if settings.enable_fallback:
        return FallbackClassifier(primary=primary, secondary=KeywordClassifier())
    return primary


@lru_cache(maxsize=1)
def get_knowledge_base() -> KnowledgeBase:
    return JsonKnowledgeBase()


def get_diagnosis_service() -> DiagnosisService:
    """Залежність роутера. Підміняється в тестах через dependency_overrides."""
    return DiagnosisService(
        classifier=get_classifier(),
        knowledge_base=get_knowledge_base(),
        current_year=settings.current_year,
    )
