"""Чисті функції оцінки: терміновість, вартість, тривалість.

Без побічних ефектів і без залежностей — повністю покриваються unit-тестами.
"""

from app.domain.models import ValueRange

RED_KEYWORDS = (
    "кипить", "закипа", "дим", "червоній зоні", "червона зона",
    "не гальму", "відмовили гальма", "обірвало", "іскри", "горить", "перегрів",
)

YELLOW_KEYWORDS = (
    "стук", "скрип", "скреж", "шум", "вібр", "троїть", "трої",
    "плавают", "гул", "люфт", "туго", "не заводить", "не крутить",
    "пробуксов", "не вмикаєт", "пищ", "брязк", "теча", "витіка",
)

RED_ADVICE = "не їхати, потрібен евакуатор"

#: Приріст вартості на кожен рік віку автомобіля.
AGE_FACTOR_PER_YEAR = 0.015
#: Максимальний сумарний приріст вартості за віком.
MAX_AGE_FACTOR = 0.5


def calculate_urgency(description: str, warning_light: bool, default_advice: str) -> tuple[str, str]:
    """Повертає пару (рівень терміновості, порада)."""
    text = (description or "").lower()

    if any(keyword in text for keyword in RED_KEYWORDS):
        return "red", RED_ADVICE

    if warning_light:
        return "yellow", default_advice

    if any(keyword in text for keyword in YELLOW_KEYWORDS):
        return "yellow", default_advice

    return "green", default_advice


def age_multiplier(year: int, current_year: int) -> float:
    """Коефіцієнт подорожчання ремонту залежно від віку автомобіля."""
    age = max(0, current_year - year)
    return 1.0 + min(MAX_AGE_FACTOR, age * AGE_FACTOR_PER_YEAR)


def estimate_cost(base: dict[str, float], year: int, current_year: int) -> ValueRange:
    """Масштабує базовий діапазон вартості й округлює до сотень гривень."""
    multiplier = age_multiplier(year, current_year)
    return ValueRange(
        min=round(base["min"] * multiplier, -2),
        max=round(base["max"] * multiplier, -2),
    )
