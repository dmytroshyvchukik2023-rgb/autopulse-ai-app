# Architecture

![Архітектура AutoPulse AI](architecture.png)

## Компоненти

### Мобільний застосунок (`mobile/`)

Kotlin, Jetpack Compose, Material 3.

| Файл | Відповідальність |
|---|---|
| `MainActivity.kt` | Точка входу, встановлює тему й екран |
| `ui/DiagnoseScreen.kt` | Форма введення, відображення станів, результату та історії сесії (`HistorySection`, `HistoryRow`) |
| `ui/DiagnoseViewModel.kt` | Стан екрана (`StateFlow`), валідація полів, виклик API, обробка помилок, історія сесії |
| `ui/theme/` | Кольори, типографіка, тема Material 3 |
| `network/ApiService.kt` | Опис endpoint для Retrofit |
| `network/RetrofitClient.kt` | Налаштування Retrofit, Gson, OkHttp, таймаути, `BASE_URL` з `BuildConfig` |
| `network/Models.kt` | DTO: `DiagnoseRequest`, `DiagnoseResponse`, `RangeDto` |
| `ui/HistoryScreen.kt` | Екран локальної історії: список, порожній стан, деталі запису, видалення, очищення |
| `data/HistoryEntry.kt` | Модель запису локальної історії |
| `data/HistoryDbHelper.kt` | Схема локальної бази SQLite |
| `data/HistoryRepository.kt` | Операції з базою, відокремлені від інтерфейсу |

Стан екрана описаний запечатаним інтерфейсом `DiagnoseUiState`:
`Idle`, `Loading`, `Success(result)`, `Error(message)`.

Окремо від стану екрана `DiagnoseViewModel` тримає `_history: MutableStateFlow<List<HistoryEntry>>` —
історію успішних діагностик, завантажену з локальної бази. Після успішної відповіді запис
додається в базу через `HistoryRepository`, після чого список перечитується. Помилки до історії
не потрапляють. Деталі сховища — у [local-storage.md](local-storage.md).

Навігація між двома екранами реалізована станом `showHistory` у `MainActivity`
без окремої бібліотеки навігації; апаратна кнопка «Назад» обробляється через `BackHandler`.

### Backend (`backend/`)

Python, FastAPI, Pydantic v2, scikit-learn. Після рефакторингу (ЛР5) розділений на шари;
докладно — у [refactoring-report.md](refactoring-report.md).

| Шар | Файл | Відповідальність |
|---|---|---|
| Складання | `app/main.py` | Створення застосунку, CORS, реєстрація обробників помилок і роутерів |
| HTTP | `app/api/routes/health.py` | `GET /health`, показує активний провайдер класифікатора |
| HTTP | `app/api/routes/diagnose.py` | `POST /diagnose`: запит → сервіс → відповідь, генерація `request_id` і часу |
| HTTP | `app/api/error_handlers.py` | Перетворення доменних помилок на HTTP-коди |
| HTTP | `app/api/dependencies.py` | Composition root: складання конкретних реалізацій, DI через `Depends` |
| Схеми | `app/schemas/diagnose.py` | Pydantic-моделі запиту й відповіді, валідація меж, мапери в домен і назад |
| Прикладний | `app/services/diagnosis_service.py` | Сценарій діагностики; не знає про FastAPI та scikit-learn |
| Прикладний | `app/services/estimation.py` | Чисті функції терміновості, вікового коефіцієнта та вартості |
| Домен | `app/domain/models.py` | `SymptomInput`, `Prediction`, `Diagnosis`, `ValueRange` |
| Домен | `app/domain/errors.py` | `DomainError` та нащадки, без жодного `HTTPException` |
| Домен | `app/domain/interfaces.py` | `Protocol`: `SystemClassifier`, `KnowledgeBase` |
| Інфраструктура | `app/infrastructure/providers/sklearn_classifier.py` | Реальний класифікатор; єдине місце імпорту scikit-learn |
| Інфраструктура | `app/infrastructure/providers/keyword_classifier.py` | Друга реалізація на правилах: резерв у продакшені, fake у тестах |
| Інфраструктура | `app/infrastructure/providers/fallback_classifier.py` | Декоратор «основний + резервний» |
| Інфраструктура | `app/infrastructure/knowledge_base.py` | `JsonKnowledgeBase` і `InMemoryKnowledgeBase` |
| Конфігурація | `app/core/config.py` | Провайдер, прапорець fallback, параметри, секрети |
| Тести | `backend/tests/` | 23 тести на pytest без мережі й без реальної моделі |

## Потік даних

```
Користувач
   │ вводить дані й натискає «Діагностувати»
   ▼
DiagnoseScreen  ──►  DiagnoseViewModel
                         │ валідація на клієнті
                         │ стан → Loading
                         ▼
                    RetrofitClient / ApiService
                         │ POST /diagnose (JSON)
                         ▼
                    api/routes/diagnose.py
                         │ валідація Pydantic (schemas/diagnose.py)
                         │ схема → доменна модель SymptomInput
                         ▼
                    services/diagnosis_service.py
                         ├─► SystemClassifier.predict()  (Protocol)
                         │      ├── SklearnClassifier    (реальний)
                         │      └── KeywordClassifier    (резервний / fake)
                         ├─► KnowledgeBase.get()         (Protocol)
                         └─► services/estimation.py      (чисті функції)
                         │ доменна модель Diagnosis
                         ▼
                    schemas → JSON-відповідь
                         │
                         ▼
                    DiagnoseViewModel → стан Success
                         │
                         ├─► HistoryRepository.insert() → SQLite
                         │        (лише успішний результат)
                         ▼
                    DiagnoseScreen показує картку результату
                    і три останні записи історії;
                    повний список — на екрані HistoryScreen
```

У разі збою на будь-якому кроці стан переходить у `Error`, користувач бачить
узагальнене повідомлення й кнопку «Спробувати ще раз».

## Мережа

Адреса backend задається не в коді, а через `buildConfigField` у
`mobile/app/build.gradle.kts` і читається як `BuildConfig.BASE_URL`.

| Середовище | Значення | Примітка |
|---|---|---|
| Емулятор (основний спосіб) | `http://localhost:8000/` | Потребує `adb reverse tcp:8000 tcp:8000` |
| Емулятор (альтернатива) | `http://10.0.2.2:8000/` | Може блокуватися брандмауером Windows |
| Фізичний пристрій | `http://<IP-ПК>:8000/` | Спільна Wi-Fi мережа, backend слухає `0.0.0.0` |

## Архітектурні межі станом на зараз

`DiagnoseViewModel` наразі поєднує валідацію, виклик мережі й формування повідомлень
для UI, а DTO з мережевого шару використовуються безпосередньо як модель екрана.
Це свідоме спрощення MVP; розділення відповідальності заплановане на
Лабораторну роботу №5 (див. `known-limitations.md`).
