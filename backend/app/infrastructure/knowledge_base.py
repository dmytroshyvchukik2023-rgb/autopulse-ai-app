"""Реалізація довідника ремонтних робіт поверх JSON-файлу."""

import json
from pathlib import Path
from typing import Any

from app.domain.errors import KnowledgeBaseUnavailable

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "knowledge_base.json"

DEFAULT_ENTRY: dict[str, Any] = {
    "system": "unknown",
    "system_ua": "Невідома система",
    "cost_uah": {"min": 1000, "max": 5000},
    "duration_hours": {"min": 1.0, "max": 3.0},
    "default_advice": "Рекомендується загальна діагностика на сервісі.",
}


class JsonKnowledgeBase:
    """Читає базу знань із JSON-файлу один раз і тримає в пам'яті."""

    def __init__(self, path: Path | str | None = None):
        self._path = Path(path) if path else DEFAULT_PATH
        self._data = self._load()

    def _load(self) -> dict[str, Any]:
        if not self._path.exists():
            raise KnowledgeBaseUnavailable(
                f"Файл бази знань не знайдено: {self._path.name}"
            )
        try:
            with open(self._path, "r", encoding="utf-8") as handle:
                return json.load(handle)
        except json.JSONDecodeError as exc:
            raise KnowledgeBaseUnavailable("Файл бази знань пошкоджений.") from exc

    def get(self, system: str) -> dict[str, Any]:
        entry = self._data.get(system)
        if entry is None:
            fallback = dict(DEFAULT_ENTRY)
            fallback["system"] = system
            return fallback
        return entry


class InMemoryKnowledgeBase:
    """Друга реалізація того ж контракту — для тестів без файлової системи."""

    def __init__(self, data: dict[str, Any] | None = None):
        self._data = data or {}

    def get(self, system: str) -> dict[str, Any]:
        entry = self._data.get(system)
        if entry is None:
            fallback = dict(DEFAULT_ENTRY)
            fallback["system"] = system
            return fallback
        return entry
