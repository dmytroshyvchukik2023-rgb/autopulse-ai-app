"""Тести контрольного розширення: fallback-провайдер."""

import pytest

from app.domain.errors import ClassifierUnavailable
from app.infrastructure.providers.fallback_classifier import FallbackClassifier
from app.infrastructure.providers.keyword_classifier import KeywordClassifier
from tests.conftest import BrokenClassifier, FakeClassifier


def test_primary_result_is_used_when_available():
    """Поки основний класифікатор працює, резервний не викликається."""
    classifier = FallbackClassifier(primary=FakeClassifier(system="brakes"), secondary=KeywordClassifier())

    prediction = classifier.predict("скрипить при гальмуванні")

    assert prediction.system == "brakes"
    assert prediction.source == "model"


def test_secondary_is_used_when_primary_fails():
    """Збій основного AI не доходить до користувача — відповідає резервний."""
    classifier = FallbackClassifier(primary=BrokenClassifier(), secondary=KeywordClassifier())

    prediction = classifier.predict("кипить антифриз у радіаторі")

    assert prediction.system == "cooling"
    assert prediction.source == "fallback"


def test_error_propagates_when_both_fail():
    """Якщо резервний теж не може відповісти, помилка контрольована."""
    classifier = FallbackClassifier(primary=BrokenClassifier(), secondary=KeywordClassifier())

    with pytest.raises(ClassifierUnavailable):
        classifier.predict("   ")


def test_keyword_classifier_is_interchangeable_with_protocol():
    """Друга реалізація задовольняє той самий контракт."""
    classifier = KeywordClassifier()

    prediction = classifier.predict("стукає підвіска на ямах")

    assert prediction.system == "suspension"
    assert 0.0 < prediction.confidence <= 1.0
    assert classifier.name == "keyword"
