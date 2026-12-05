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
{ "status": "ok", "service": "AutoPulse AI", "classifier": "fallback" }
```

Поле `classifier` показує активну реалізацію: `sklearn`, `keyword` або `fallback`.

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
| `source` | string \| null | джерело результату: `model` — основний класифікатор, `rules` — класифікатор на правилах, `fallback` — резервний після збою основного |
| `confident` | boolean | чи перевищила впевненість поріг `CONFIDENCE_THRESHOLD` (типово 0.25). При `false` поле `advice` містить пояснення, а не рекомендацію з довідника |
| `alternatives` | array | до двох наступних за ймовірністю систем: `{ "system", "system_ua", "confidence" }` |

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
  "diagnosed_at": "2026-12-05T16:00:19+00:00",
  "source": "model",
  "confident": true,
  "alternatives": [
    { "system": "suspension", "system_ua": "Підвіска та ходова", "confidence": 0.21 },
    { "system": "tires", "system_ua": "Шини та колеса", "confidence": 0.10 }
  ]
}
```

---

## Помилки

| Код | Коли | Тіло |
|---|---|---|
| `422` | Схема запиту не пройшла валідацію | `{ "detail": "Помилка валідації вхідних даних", "code": "validation_error", "errors": [...] }` |
| `422` | `InvalidSymptomDescription` | `{ "detail": "Опис симптому занадто короткий або порожній.", "code": "invalid_description" }` |
| `503` | `ClassifierUnavailable` | `{ "detail": "Сервіс діагностики тимчасово недоступний. Спробуйте пізніше.", "code": "classifier_unavailable" }` |
| `503` | `KnowledgeBaseUnavailable` | `{ "detail": "Довідник ремонтних робіт недоступний. Спробуйте пізніше.", "code": "knowledge_base_unavailable" }` |
| `400` | Інша доменна помилка | `{ "detail": "Не вдалося опрацювати запит діагностики.", "code": "domain_error" }` |
| `500` | Непередбачений виняток | `{ "detail": "Внутрішня помилка сервера. Спробуйте пізніше.", "code": "internal_error" }` |

Поле `code` додане в ЛР5 і дозволяє клієнту розрізняти причини без розбору тексту.
Відповідність доменних помилок кодам HTTP задана таблицею `ERROR_STATUS_MAP`
у `app/api/error_handlers.py`.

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
| ЛР5 | Додано `source` у відповідь `/diagnose`, `classifier` у `/health`, поле `code` у помилках | Поля необов'язкові й лише додані; Gson на клієнті ігнорує невідомі поля, тому мобільний застосунок не змінювався |
| ЛР6 | Додано `confident` і `alternatives` у відповідь `/diagnose` | Поля мають значення за замовчуванням (`true` і `[]`) з обох боків; старі збірки застосунку продовжують працювати |
