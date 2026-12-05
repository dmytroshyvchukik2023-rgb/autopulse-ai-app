import json
from pathlib import Path
from app.models import DiagnoseRequest, DiagnoseResponse, RangeValue

KNOWLEDGE_BASE_PATH = Path(__file__).parent / "knowledge_base.json"


def load_knowledge_base():
    if KNOWLEDGE_BASE_PATH.exists():
        with open(KNOWLEDGE_BASE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


KB = load_knowledge_base()

RED_KEYWORDS = [
    "кипить", "закипа", "дим", "червоній зоні", "червона зона",
    "не гальму", "відмовили гальма", "обірвало", "іскри", "горить", "перегрів"
]

YELLOW_KEYWORDS = [
    "стук", "скрип", "скреж", "шум", "вібр", "троїть", "трої",
    "плавают", "гул", "люфт", "туго", "не заводить", "не крутить",
    "пробуксов", "не вмикаєт", "пищ", "брязк", "теча", "витіка"
]


def calculate_urgency_and_advice(description: str, warning_light: bool, default_advice: str) -> tuple[str, str]:
    desc_lower = description.lower()
    has_critical = any(kw in desc_lower for kw in RED_KEYWORDS)
    
    if has_critical:
        return "red", "не їхати, потрібен евакуатор"
        
    if warning_light:
        return "yellow", default_advice

    for kw in YELLOW_KEYWORDS:
        if kw in desc_lower:
            return "yellow", default_advice
            
    return "green", default_advice


def estimate_repair(request: DiagnoseRequest, system: str, confidence: float) -> DiagnoseResponse:
    sys_data = KB.get(system, {
        "system": system,
        "system_ua": "Невідома система",
        "cost_uah": {"min": 1000, "max": 5000},
        "duration_hours": {"min": 1.0, "max": 3.0},
        "default_advice": "Рекомендується загальна діагностика на сервісі."
    })

    # Age adjustment calculation (current year 2026)
    current_year = 2026
    car_age = max(0, current_year - request.year)
    age_multiplier = 1.0 + min(0.5, car_age * 0.015)

    base_min_cost = sys_data["cost_uah"]["min"]
    base_max_cost = sys_data["cost_uah"]["max"]

    adjusted_min_cost = round(base_min_cost * age_multiplier, -2)
    adjusted_max_cost = round(base_max_cost * age_multiplier, -2)

    urgency, advice = calculate_urgency_and_advice(request.description, request.warning_light, sys_data["default_advice"])

    disclaimer = "Увага! Усі розрахунки та оцінки є орієнтовними. Остаточна вартість та тривалість ремонту визначається після фізичної діагностики на СТО."

    return DiagnoseResponse(
        system=sys_data["system"],
        system_ua=sys_data["system_ua"],
        confidence=confidence,
        urgency=urgency,
        advice=advice,
        cost_uah=RangeValue(min=adjusted_min_cost, max=adjusted_max_cost),
        duration_hours=RangeValue(min=sys_data["duration_hours"]["min"], max=sys_data["duration_hours"]["max"]),
        disclaimer=disclaimer
    )
