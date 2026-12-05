"""Unit-тести чистих функцій оцінки."""

import pytest

from app.services.estimation import age_multiplier, calculate_urgency, estimate_cost

DEFAULT_ADVICE = "Загальна діагностика."


@pytest.mark.parametrize(
    "description,expected",
    [
        ("кипить антифриз", "red"),
        ("перегрів двигуна", "red"),
        ("стукає підвіска на ямах", "yellow"),
        ("пробуксовує зчеплення", "yellow"),
        ("планова перевірка перед поїздкою", "green"),
    ],
)
def test_urgency_by_keyword(description, expected):
    urgency, _ = calculate_urgency(description, warning_light=False, default_advice=DEFAULT_ADVICE)
    assert urgency == expected


def test_red_keyword_overrides_warning_light():
    urgency, advice = calculate_urgency("кипить антифриз", True, DEFAULT_ADVICE)
    assert urgency == "red"
    assert advice == "не їхати, потрібен евакуатор"


def test_age_multiplier_is_capped():
    assert age_multiplier(2026, 2026) == pytest.approx(1.0)
    assert age_multiplier(1980, 2026) == pytest.approx(1.5)


def test_estimate_cost_rounds_to_hundreds():
    result = estimate_cost({"min": 1234, "max": 6789}, year=2026, current_year=2026)
    assert result.min % 100 == 0
    assert result.max % 100 == 0
