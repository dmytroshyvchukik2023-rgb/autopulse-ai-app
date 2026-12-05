"""Тести прикладного сценарію без мережі та без реальної моделі."""

import pytest

from app.domain.errors import InvalidSymptomDescription
from app.domain.models import SymptomInput
from app.services.diagnosis_service import DiagnosisService
from tests.conftest import FakeClassifier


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


def test_returns_diagnosis_for_known_system(knowledge_base, fake_classifier):
    """Сценарій складає повний результат із даних класифікатора та довідника."""
    service = DiagnosisService(fake_classifier, knowledge_base, current_year=2026)

    result = service.diagnose(make_input())

    assert result.system == "brakes"
    assert result.system_ua == "Гальмівна система"
    assert result.confidence == pytest.approx(0.42)
    assert result.advice == "Перевірте гальмівні колодки."
    assert result.disclaimer
    assert fake_classifier.calls == ["скрипить при гальмуванні на швидкості"]


def test_raises_domain_error_on_short_description(knowledge_base, fake_classifier):
    """Занадто короткий опис відхиляється до виклику класифікатора."""
    service = DiagnosisService(fake_classifier, knowledge_base)

    with pytest.raises(InvalidSymptomDescription):
        service.diagnose(make_input(description="   шум "))

    assert fake_classifier.calls == []


def test_critical_keyword_gives_red_urgency(knowledge_base):
    """Червоне ключове слово підвищує терміновість незалежно від системи."""
    service = DiagnosisService(FakeClassifier(system="cooling"), knowledge_base)

    result = service.diagnose(
        make_input(description="кипить антифриз, температура у червоній зоні")
    )

    assert result.urgency == "red"
    assert result.advice == "не їхати, потрібен евакуатор"


def test_warning_light_raises_urgency_to_yellow(knowledge_base, fake_classifier):
    """Увімкнений індикатор на панелі дає щонайменше жовтий рівень."""
    service = DiagnosisService(fake_classifier, knowledge_base)

    result = service.diagnose(
        make_input(description="щось не так з автомобілем", warning_light=True)
    )

    assert result.urgency == "yellow"


def test_older_car_costs_more(knowledge_base, fake_classifier):
    """Вік автомобіля масштабує діапазон вартості."""
    service = DiagnosisService(fake_classifier, knowledge_base, current_year=2026)

    new_car = service.diagnose(make_input(year=2026))
    old_car = service.diagnose(make_input(year=1990))

    assert old_car.cost_uah.max > new_car.cost_uah.max


def test_unknown_system_falls_back_to_default_entry(knowledge_base):
    """Система, якої немає в довіднику, не ламає сценарій."""
    service = DiagnosisService(FakeClassifier(system="turbo"), knowledge_base)

    result = service.diagnose(make_input())

    assert result.system == "turbo"
    assert result.system_ua == "Невідома система"
    assert result.cost_uah.max > 0
