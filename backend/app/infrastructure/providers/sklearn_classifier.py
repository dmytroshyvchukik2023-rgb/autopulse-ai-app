"""Реальна реалізація SystemClassifier на scikit-learn.

Конкретна ML-бібліотека використовується ЛИШЕ в цьому файлі.

ЛР6 (варіант А) розширює функцію трьома змінами:
  * навчальна вибірка 49 → 147 фраз;
  * поріг упевненості: нижче за нього результат позначається як ненадійний;
  * список альтернативних систем із ймовірностями як додатковий контекст.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from app.domain.errors import ClassifierUnavailable
from app.domain.models import Prediction
from app.infrastructure.providers.training_data import TRAINING_DATA

#: Скільки альтернативних систем повертати разом з основною.
TOP_K = 3

#: Нижче цього значення результат вважається ненадійним.
DEFAULT_CONFIDENCE_THRESHOLD = 0.25


class SklearnClassifier:
    """TF-IDF + Logistic Regression. Навчається один раз при створенні."""

    name = "sklearn"

    def __init__(
        self,
        training_data: list[tuple[str, str]] | None = None,
        confidence_threshold: float = DEFAULT_CONFIDENCE_THRESHOLD,
    ):
        self._data = training_data or TRAINING_DATA
        self._threshold = confidence_threshold
        self._pipeline = Pipeline(
            [
                ("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True)),
                ("clf", LogisticRegression(max_iter=1000, C=4.0)),
            ]
        )
        self._train()

    def _train(self) -> None:
        texts = [item[0] for item in self._data]
        labels = [item[1] for item in self._data]
        self._pipeline.fit(texts, labels)

    def predict(self, description: str) -> Prediction:
        text = (description or "").strip()
        if not text:
            raise ClassifierUnavailable("Порожній опис не може бути класифікований.")

        try:
            probabilities = self._pipeline.predict_proba([text])[0]
            classes = self._pipeline.classes_
        except Exception as exc:  # pragma: no cover - захист від збою бібліотеки
            raise ClassifierUnavailable() from exc

        ranked = sorted(
            ((str(system), float(score)) for system, score in zip(classes, probabilities)),
            key=lambda pair: pair[1],
            reverse=True,
        )

        best_system, best_score = ranked[0]
        confidence = max(0.1, min(0.99, best_score))

        return Prediction(
            system=best_system,
            confidence=confidence,
            source="model",
            is_confident=best_score >= self._threshold,
            alternatives=tuple(ranked[1:TOP_K]),
        )
