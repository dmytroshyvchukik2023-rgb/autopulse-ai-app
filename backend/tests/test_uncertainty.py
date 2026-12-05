"""Тести ЛР6: обробка невпевненого результату та альтернативні системи."""

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_diagnosis_service
from app.domain.models import SymptomInput
from app.infrastructure.knowledge_base import InMemoryKnowledgeBase
from app.infrastructure.providers.keyword_classifier import KeywordClassifier
from app.main import app
from app.services.diagnosis_service import UNCERTAIN_ADVICE, DiagnosisService
from tests.conftest import KB_DATA, FakeClassifier


def make_input(**overrides) -> SymptomInput:
    data = {
        "make": "Toyota Camry",
        "year": 2014,
        "mileage_km": 165000,
        "description": "скрипить при гальмуванні на швидкості",
        "warning_light": False,
    }
    data.update(overrides)
    return SymptomInput(**data)


def test_confident_prediction_keeps_normal_advice(knowledge_base, fake_classifier):
    """Надійний результат віддає звичайну рекомендацію з довідника."""
    service = DiagnosisService(fake_classifier, knowledge_base)

    result = service.diagnose(make_input())

    assert result.confident is True
    assert result.advice == "Перевірте гальмівні колодки."


def test_uncertain_prediction_is_marked_and_explained(knowledge_base):
    """Ненадійний результат не видається за визначену несправність."""
    classifier = FakeClassifier(system="brakes", confidence=0.14, is_confident=False)
    service = DiagnosisService(classifier, knowledge_base)

    result = service.diagnose(make_input(description="щось негаразд із автомобілем"))

    assert result.confident is False
    assert result.advice == UNCERTAIN_ADVICE
    assert "Додайте деталей" in result.advice


def test_red_urgency_survives_uncertainty(knowledge_base):
    """Критичний симптом залишається червоним навіть за низької впевненості.

    Рівень терміновості рахується правилами й не залежить від моделі —
    це свідоме рішення заради безпеки водія.
    """
    classifier = FakeClassifier(system="cooling", confidence=0.12, is_confident=False)
    service = DiagnosisService(classifier, knowledge_base)

    result = service.diagnose(make_input(description="кипить антифриз у радіаторі"))

    assert result.confident is False
    assert result.urgency == "red"
    assert result.advice == "не їхати, потрібен евакуатор"


def test_alternatives_are_resolved_to_ukrainian_names(knowledge_base):
    """Альтернативи повертаються з назвами систем, а не лише кодами."""
    classifier = FakeClassifier(
        system="brakes",
        alternatives=(("cooling", 0.21), ("turbo", 0.07)),
    )
    service = DiagnosisService(classifier, knowledge_base)

    result = service.diagnose(make_input())

    assert [item.system for item in result.alternatives] == ["cooling", "turbo"]
    assert result.alternatives[0].system_ua == "Система охолодження"
    assert result.alternatives[1].system_ua == "Невідома система"
    assert result.alternatives[0].confidence == pytest.approx(0.21)


def test_keyword_classifier_is_never_confident():
    """Результат правил завжди позначається як ненадійний."""
    prediction = KeywordClassifier().predict("кипить антифриз")

    assert prediction.system == "cooling"
    assert prediction.is_confident is False


def test_api_exposes_confidence_flag_and_alternatives():
    """Нові поля доходять до клієнта у відповіді HTTP."""
    classifier = FakeClassifier(
        system="brakes",
        confidence=0.18,
        is_confident=False,
        alternatives=(("cooling", 0.17),),
    )
    app.dependency_overrides[get_diagnosis_service] = lambda: DiagnosisService(
        classifier, InMemoryKnowledgeBase(KB_DATA), current_year=2026
    )

    with TestClient(app) as client:
        response = client.post(
            "/diagnose",
            json={
                "make": "Toyota Camry",
                "year": 2014,
                "mileage_km": 165000,
                "description": "якийсь дивний звук",
                "warning_light": False,
            },
        )

    app.dependency_overrides.clear()

    assert response.status_code == 200
    body = response.json()
    assert body["confident"] is False
    assert body["alternatives"][0]["system_ua"] == "Система охолодження"
