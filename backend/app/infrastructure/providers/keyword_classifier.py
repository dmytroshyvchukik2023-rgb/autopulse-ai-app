"""Легка реалізація SystemClassifier на правилах.

Використовується у двох ролях:
  * як fallback, коли основний класифікатор недоступний;
  * як fake-реалізація в автоматизованих тестах (не потребує scikit-learn).

Повністю взаємозамінна зі SklearnClassifier: той самий контракт SystemClassifier.
"""

from app.domain.errors import ClassifierUnavailable
from app.domain.models import Prediction

#: Ключові слова по системах автомобіля. Перший збіг визначає систему.
SYSTEM_KEYWORDS: dict[str, tuple[str, ...]] = {
    "brakes": ("гальм", "колодк", "педал", "дисков"),
    "cooling": ("антифриз", "охолодж", "радіатор", "перегрі", "кипит", "пічк"),
    "transmission": ("коробк", "передач", "зчеплен", "автомат", "кпп"),
    "electrics": ("акумулятор", "стартер", "генератор", "фар", "проводк", "запобіжник"),
    "tires": ("колес", "шин", "гум", "тиск"),
    "suspension": ("підвіск", "амортизатор", "сайлентблок", "важіл", "маточин"),
    "engine": ("двигун", "мотор", "оберт", "масл", "компрес", "запалюванн"),
}

#: Впевненість правила навмисно нижча за типову впевненість моделі,
#: щоб у відповіді було видно, що результат отримано спрощеним способом.
#: Результат правил завжди позначається як ненадійний (is_confident=False).
RULE_CONFIDENCE = 0.15
DEFAULT_SYSTEM = "engine"


class KeywordClassifier:
    """Визначає систему за входженням ключових слів у опис."""

    name = "keyword"

    def predict(self, description: str) -> Prediction:
        text = (description or "").strip().lower()
        if not text:
            raise ClassifierUnavailable("Порожній опис не може бути класифікований.")

        for system, keywords in SYSTEM_KEYWORDS.items():
            if any(keyword in text for keyword in keywords):
                return Prediction(
                    system=system,
                    confidence=RULE_CONFIDENCE,
                    source="rules",
                    is_confident=False,
                )

        return Prediction(
            system=DEFAULT_SYSTEM,
            confidence=0.1,
            source="rules",
            is_confident=False,
        )
