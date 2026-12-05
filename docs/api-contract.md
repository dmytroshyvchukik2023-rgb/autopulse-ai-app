# API Contract

Базова адреса при локальному запуску: `http://127.0.0.1:8000`
Swagger UI: `http://127.0.0.1:8000/docs`
Формат: JSON, кодування UTF-8.

Детальні приклади з `curl` — у [API.md](API.md). Цей документ фіксує сам контракт.

---

## GET /health

Перевірка доступності сервісу. Параметрів не приймає.

**200 OK**

```json
{ "status": "ok", "service": "AutoPulse AI" }
```

---

## POST /diagnose

### Модель запиту — `DiagnoseRequest`

| Поле | Тип | Обов'язкове | Обмеження |
|---|---|---|---|
| `make` | string | так | довжина 2–40 |
| `year` | integer | так | 1980 ≤ year ≤ 2026 |
| `mileage_km` | integer | так | 0 ≤ mileage_km ≤ 1 500 000 |
| `description` | string | так | ≥ 5 символів після `strip()` |
| `warning_light` | boolean | ні | типово `false` |

```json
{
  "make": "Toyota Camry",
  "year": 2014,
  "mileage_km": 168000,
  "description": "скрипить і вібрує при гальмуванні на швидкості",
  "warning_light": false
}
```

### Модель відповіді — `DiagnoseResponse`

| Поле | Тип | Опис |
|---|---|---|
| `system` | string | один з: `brakes`, `suspension`, `engine`, `transmission`, `electrics`, `tires`, `cooling` |
| `system_ua` | string | назва системи українською |
| `confidence` | float | 0.1 ≤ confidence ≤ 0.99 |
| `urgency` | string | `green` \| `yellow` \| `red` |
| `advice` | string | рекомендація |
| `cost_uah` | `RangeValue` | `{ "min": float, "max": float }` |
| `duration_hours` | `RangeValue` | `{ "min": float, "max": float }` |
| `disclaimer` | string | застереження про орієнтовність |
| `request_id` | string \| null | UUID4 конкретного запиту, генерується на backend |
| `diagnosed_at` | string \| null | час діагностики в UTC, ISO 8601 (наприклад `2026-12-05T16:02:54+00:00`) |

```json
{
  "system": "brakes",
  "system_ua": "Гальмівна система",
  "confidence": 0.31,
  "urgency": "yellow",
  "advice": "Перевірте стан гальмівних колодок, дисків та рівня гальмівної рідини.",
  "cost_uah": { "min": 1400.0, "max": 7700.0 },
  "duration_hours": { "min": 1.0, "max": 4.0 },
  "disclaimer": "Увага! Усі розрахунки та оцінки є орієнтовними...",
  "request_id": "9ba76808-47b9-478c-9c9b-fb93d9a57c36",
  "diagnosed_at": "2026-12-05T16:00:19+00:00"
}
```

---

## Помилки

| Код | Коли | Тіло |
|---|---|---|
| `422` | Дані не пройшли валідацію Pydantic | `{ "detail": "Помилка валідації вхідних даних", "errors": [...] }` |
| `400` | Збій обробки діагностики | `{ "detail": "Не вдалося опрацювати запит діагностики. Спробуйте змінити опис симптому." }` |
| `500` | Внутрішня помилка | `{ "detail": "Внутрішня помилка сервера. Спробуйте пізніше." }` |

Внутрішні повідомлення Python і stack trace у відповідь не потрапляють.

---

## Правила зміни контракту

- Будь-яка зміна полів вимагає синхронного оновлення `backend/app/models.py`
  та `mobile/.../network/Models.kt`.
- Нові поля відповіді додаються як необов'язкові, щоб старі збірки застосунку
  не падали під час розбору JSON.
- Після зміни контракту оновлюються цей файл, `API.md` та `architecture.md`.

### Історія змін контракту

| Коли | Зміна | Сумісність |
|---|---|---|
| ЛР2 | Початковий контракт | — |
| ЛР3 | Додано `request_id` і `diagnosed_at` | Поля необов'язкові з обох боків (`Optional[str] = None` у Pydantic, `String? = null` у Kotlin), старі збірки застосунку продовжують працювати |
