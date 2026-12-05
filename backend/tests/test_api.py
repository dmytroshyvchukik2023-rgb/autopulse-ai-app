"""Тести HTTP-рівня з підміною залежностей. Реальна модель не використовується."""

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_classifier, get_diagnosis_service
from app.main import app
from app.services.diagnosis_service import DiagnosisService
from tests.conftest import KB_DATA, FakeClassifier, UnavailableClassifier
from app.infrastructure.knowledge_base import InMemoryKnowledgeBase

VALID_PAYLOAD = {
    "make": "Toyota Camry",
    "year": 2014,
    "mileage_km": 165000,
    "description": "скрипить при гальмуванні на швидкості",
    "warning_light": False,
}


def override_service(classifier) -> DiagnosisService:
    return DiagnosisService(classifier, InMemoryKnowledgeBase(KB_DATA), current_year=2026)


@pytest.fixture
def client():
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_health_reports_active_classifier(client):
    app.dependency_overrides[get_classifier] = lambda: FakeClassifier()

    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["classifier"] == "fake"


def test_diagnose_returns_full_result(client):
    app.dependency_overrides[get_diagnosis_service] = lambda: override_service(FakeClassifier())

    response = client.post("/diagnose", json=VALID_PAYLOAD)

    assert response.status_code == 200
    body = response.json()
    assert body["system"] == "brakes"
    assert body["urgency"] in {"green", "yellow", "red"}
    assert body["request_id"]
    assert body["diagnosed_at"].endswith("+00:00")
    assert body["disclaimer"]


def test_schema_validation_returns_422(client):
    app.dependency_overrides[get_diagnosis_service] = lambda: override_service(FakeClassifier())

    response = client.post("/diagnose", json={**VALID_PAYLOAD, "year": 1900, "description": ""})

    assert response.status_code == 422
    body = response.json()
    assert body["code"] == "validation_error"
    assert body["errors"]


def test_classifier_failure_returns_controlled_503(client):
    """Збій AI перетворюється на зрозумілу відповідь без технічних деталей."""
    app.dependency_overrides[get_diagnosis_service] = lambda: override_service(UnavailableClassifier())

    response = client.post("/diagnose", json=VALID_PAYLOAD)

    assert response.status_code == 503
    body = response.json()
    assert body["code"] == "classifier_unavailable"
    assert "Traceback" not in response.text
    assert "RuntimeError" not in response.text


def test_repeated_request_returns_new_request_id(client):
    """Повторний запит обслуговується незалежно від попереднього."""
    app.dependency_overrides[get_diagnosis_service] = lambda: override_service(FakeClassifier())

    first = client.post("/diagnose", json=VALID_PAYLOAD).json()
    second = client.post("/diagnose", json=VALID_PAYLOAD).json()

    assert first["request_id"] != second["request_id"]
